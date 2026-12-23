import string
from queries import create, read, delete, update
from security import pass_otp_hashing, token_hashing, verify_token, verify_pass_otp, get_token, get_otp
from errors import EmailTaken, NameTaken, EmailUnverified, ExpiredToken, InvalidCredentials, InvalidVerificationCode, DisqualifiedInput, AttemptLimit, ExpiredVerificationCode
from mailer import send_email
from datetime import datetime, timedelta
from flask import make_response
from json import dump


####         HELPERS

def pass_check(value):
    has_digit = any(c.isdigit() for c in value)
    has_special = any(c in string.punctuation for c in value)

    if has_digit and has_special:
        return True

    return False


##### MAIN FUNCTIONS

def signup_code_send(username, password, email):
    response = [200, {"otp_sent": False}]
    
    
    found = read("accounts", "username", username)

    if not username or found:
        raise NameTaken()

    valid_pass = pass_check(password)

    if not valid_pass:
        raise DisqualifiedInput()

    result = read("verification_codes", "email", email)

    if not result["attempts"]:
        raise AttemptLimit()

    else:

        otp = get_otp()
        otp_hash = pass_otp_hashing(otp)
        
        send_email(otp, email)
        response["otp_sent"] = True


        if not result:

            addons = {
                "id": None,
                "code_hash": otp_hash,
                "expires_at": datetime.now().time() + timedelta(minutes=10),
                "email": email,
                "resends": 3,
                "attemptLimit": 5
            }
            create("verification_codes", addons)

        else:

            resend_no = read("verification_codes", "email", email)

            if resend_no == 0:
                raise AttemptLimit
            
            
            addons = [
                ("verification_codes",
                 "expires_at",
                 "datetime.now() + timedelta(minutes=10)",
                 "email",
                 email
                 ),
                ("verification_codes",
                 "code",
                 otp_hash,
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


            update(addons)
            
    return dump(response)


def register_check(username, password, email, ent_code, display_name):
    
    response = {201, {}}
    
    result = read("verification_codes", "email", email)
    
    attempt_limit = result["attemptLimit"]
    otp_hash = result["code_hash"]
    resend_no = result["resends"]
    code_expired = False
    
    if resend_no == 0:
        raise AttemptLimit
    
    current_time = datetime.now().time()
    expiry_time = result["expiry_at"]
    
    if current_time > expiry_time:
        code_expired = True
    
    
    if attempt_limit and not code_expired:
        verified = verify_pass_otp(ent_code, otp_hash)
        
        if verified:
            
            password_hash = pass_otp_hashing(password)
            
            addons = {
                "id": None,
                "username": username,
                "display_name": display_name,
                "password_hash": password_hash,
                "email": email,
                "developer": False}
            
            create("accounts", addons)
            
                    
        else:
            addons = ("verification_codes", "attempt", attempt_limit - 1,
                    "email", email)
            
            update(addons)
            raise InvalidVerificationCode()
    
    else:
        raise AttemptLimit()
    
    
    return dump(response)
    
    
def login_check(ent_username, ent_password, ip):
    
    response = [200, {"is_dev": False}]
    
    ip_check = read("ip_attempts", "ip", ip)
    
    if not ip_check:
        addons = {"ip": ip, "attempts": 4}
        create("ip_attempts", addons)
        
    attempts = ip_check["attempts"]
    
    if not attempts:
        raise AttemptLimit()
    
    if attempts:
        
        ent_username = ent_username.lower()
        
        username_exists = read("accounts", "username", ent_username)
        password_hash = username_exists["password_hash"]
        is_dev = username_exists["developer"]
        
        if username_exists:
            verified_pass = verify_pass_otp(ent_password, password_hash)
            
            if verified_pass:
                

                if is_dev: 
                    
                    response["is_dev"] = True
                
                    token = get_token()
                    token_hash = token_hashing(token)

                    cookie = make_response("Token created")
                    
                    cookie.set_cookie(
                        key="token",
                        value=token_hash,
                        max_age="864000",
                        path="/",
                        secure=True,
                        httponly=True,
                        samesite="Strict"
                    )

                    addons = {"token_hash": token_hash,
                              "expiry_at": datetime.now() + timedelta(minutes=14400)}
                    
                    create("login_tokens", addons)
                

        else:
            raise InvalidCredentials()
    
    
    return dump(response)  


def forgot_password_check(email):
    
    response = [201, {"otp_sent": False}]
    
    user = read("accounts", "email", email)
    result = read("verification_codes", "email", email)
    
    if not result["attempts"]:
        raise AttemptLimit()
    
    if not user:
        raise InvalidCredentials()
    
    else:
        
        if resend_no == 0:
            raise AttemptLimit
        
        otp = get_otp()
        otp_hash = pass_otp_hashing(otp)
                
        send_email(otp, email)
        
        response["otp_sent"] = True
        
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
                otp_hash,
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
        
        
        update(addons)
        
    return dump(response)
        
        
def reset_password_check(email, ent_code, ent_pass, rep_ent_pass):
    
    response = [200, {}]
    
    valid_pass = pass_check(ent_pass)
    
    if not valid_pass and ent_pass == rep_ent_pass:
        raise DisqualifiedInput()
    
        
    result = read("verification_codes", "email", email)
    
    attempt_limit = result["attemptLimit"]
    otp_hash = result["code_hash"]
    resend_no = result["resends"]
    code_expired = False
    
    if resend_no == 0:
        raise AttemptLimit
    
    current_time = datetime.now().time()
    expiry_time = result["expiry_at"]
    
    if current_time > expiry_time:
        
        code_expired = True
        raise ExpiredVerificationCode()
        
        
    if attempt_limit and not code_expired:
        
        verified = verify_pass_otp(ent_code, otp_hash)
        
        if verified:
            
            ent_pass_hash = pass_otp_hashing(ent_pass)
            
            addons = [
                ("accounts", "password_hash", ent_pass_hash, "email", email)
            ]
        
            update(addons)
            
            
        else:
            raise InvalidVerificationCode()
        
        
    return dump(response)