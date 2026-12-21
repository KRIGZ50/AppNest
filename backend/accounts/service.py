import string
from queries import create, read, delete, update
from security import pass_otp_hashing, token_hashing, verify_token, verify_pass_otp, get_token, get_otp
from errors import EmailTaken, NameTaken, EmailUnverified, ExpiredToken, InvalidCredentials, InvalidVerificationCode, DisqualifiedInput, AttemptLimit
from mailer import send_email
from datetime import datetime, timedelta
from flask import make_response


####         HELPERS

def pass_check(value):
    has_digit = any(c.isdigit() for c in value)
    has_special = any(c in string.punctuation for c in value)

    if has_digit and has_special:
        return True

    return False


##### MAIN FUNCTIONS

def signup_code_send(username, password, email):
    found = read("accounts", "username", username)

    if not username or found:
        raise NameTaken()

    valid_pass = pass_check(password)

    if not valid_pass:
        raise DisqualifiedInput()

    result = read("verification_codes", "email", email)

    if result["banned"]:
        raise AttemptLimit()

    else:

        otp = get_otp()
        otp_hash = pass_otp_hashing(otp)
        
        send_email(otp, email)

        if not result:

            addons = {
                "id": None,
                "code_hash": otp_hash,
                "expires_at": datetime.now() + timedelta(minutes=10),
                "email": email,
                "resends": 3,
                "attemptLimit": 5
            }
            create("verification_codes", addons)

        else:

            resend_no = read("verification_codes", "email", email)

            addons = [
                ("verification_codes",
                 "expires_at",
                 "datetime.now() + timedelta(minutes=10)",
                 "email",
                 email
                 ),
                ("verification_codes",
                 "code",
                 otp,
                 "email",
                 email
                 ),
                ("verification_codes",
                 "resend",
                 resend_no - 1,
                 "email",
                 email
                 )
            ]

            if resend_no == 0:
                raise AttemptLimit

            update(addons)


def register_check(username, password, email, ent_code):
    
    result = read("verification_codes", "email", email)
    
    attempt_limit = result["attemptLimit"]
    otp_hash = result["code_hash"]
    resend_no = result["resends"]
    
    if resend_no == 0:
        raise AttemptLimit
    
    
    if attempt_limit:
        verified = verify_pass_otp(ent_code, otp_hash)
        
        if verified:
            addons = {"id": None, "username": username}
            create("accounts", addons)
        
        else:
            addons = ("verification_codes", "attempt", attempt_limit - 1,
                    "email", email)
            
            update(addons)
            raise InvalidVerificationCode()
    
    else:
        raise AttemptLimit()
    
    
def login_check(ent_username, ent_password, ip):
    
    ip_check = read("ip_attempts", "ip", ip)
    
    if not ip_check:
        addons = {"ip": ip, "attempts": 4}
        create("ip_attempts", addons)
        
    attempts = ip_check["attempts"]
    
    if not attempts:
        raise AttemptLimit()
    
    if attempts:
        
        result = [False, False]
        
        ent_username = ent_username.lower()
        
        username_exists = read("accounts", "username", ent_username)
        password_hash = username_exists["password_hash"]
        is_dev = username_exists["developer"]
        
        if username_exists:
            verified_pass = verify_pass_otp(ent_password, password_hash)
            
            if verified_pass:
                
                result = [True, False]
                
                if is_dev: 
                
                    token = get_token()
                    token_hash = token_hashing(token)

                    response = make_response("Token created")
                    
                    response.set_cookie(
                        key="token",
                        value=token_hash,
                        max_age="864000",
                        path="/",
                        secure=True,
                        httponly=True,
                        samesite="Strict"
                    )

                
                    result = [True, True]
                

        else:
            raise InvalidCredentials()
    
    
    
    return result   