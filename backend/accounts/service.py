import string
from .queries import create, read, delete, update
from ..security import pass_otp_hashing, token_hashing, verify_token, verify_pass_otp, get_token, get_otp
from ..errors import EmailTaken, ResendLimit, NameTaken, EmailUnverified, ExpiredToken, InvalidCredentials, InvalidVerificationCode, DisqualifiedInput, AttemptLimit, ExpiredVerificationCode
from ..mailer import send_email
from datetime import datetime, timedelta
from flask import make_response
from json import dumps



####         HELPERS

def pass_check(value):
    has_digit = any(c.isdigit() for c in value)
    has_special = any(c in string.punctuation for c in value)

    if has_digit and has_special:
        return True

    return False


##### MAIN FUNCTIONS

def signup_code_send(username, password, email):
    
    response = [{}, 200]
    
    
    username_found = read("accounts", "username", username)
    email_found = read("accounts", "email", email)

    if username_found:
        raise NameTaken()
    
    if not username:
        raise InvalidCredentials()
    
    if email_found:
        raise EmailTaken()

    valid_pass = pass_check(password)

    if not valid_pass:
        raise DisqualifiedInput()

    result = read("verification_codes", "email", email)

    
    otp = get_otp()
    otp_hash = pass_otp_hashing(otp)
                    
    send_email(otp, email)
    
    
    if result:
        resend_no = result["resends"]
        
        if resend_no == 0:
            raise ResendLimit()
                            
        addons = [
                        ("verification_codes",
                         "expires_at",
                        datetime.now() + timedelta(minutes=10),
                         "email",
                         email
                         ),
                        ("verification_codes",
                         "code_hash",
                         otp_hash,
                         "email",
                         email
                         ),
                        ("verification_codes",
                         "resends",
                         resend_no - 1,
                         "email",
                         email
                         )
                    ]
        
        
        update(addons)

        
    else:
            
            
        addons = {
                            "id": None,
                            "code_hash": otp_hash,
                            "expires_at": datetime.now() + timedelta(minutes=10),
                            "email": email,
                            "resends": 3,
                            "attempts": 5
                        }
        create("verification_codes", addons)
                            
            
    return dumps(response)


def register_check(username, password, email, ent_code, display_name):
    
    
    username_found = read("accounts", "username", username)
    email_found = read("accounts", "email", email)

    if username_found:
        raise NameTaken()
    
    if not username:
        raise InvalidCredentials()
    
    if email_found:
        raise EmailTaken()

    valid_pass = pass_check(password)

    if not valid_pass:
        raise DisqualifiedInput()
    
    response = [{}, 200]
    
    result = read("verification_codes", "email", email)
    
    attempt_limit = result["attempts"]
    otp_hash = result["code_hash"]
    print("otp hash before checks", otp_hash)
    resend_no = result["resends"]
    code_expired = False
    
    if resend_no == 0:
        raise ResendLimit()
    
    current_time = datetime.now()
    expiry_time = datetime.fromisoformat(result["expires_at"])
    
    
    if current_time > expiry_time:
        code_expired = True
        raise ExpiredVerificationCode
    
    
    if attempt_limit == 0:
        raise AttemptLimit()
    

    addons = [("verification_codes", "attempts", attempt_limit - 1,
                    "email", email)]
    update(addons)
    
    print("after all checks",ent_code, otp_hash)
    verified = verify_pass_otp(ent_code, otp_hash)
    
    if not verified:
        raise InvalidVerificationCode()

    if verified:
            
        password_hash = pass_otp_hashing(password)
            
        addons = {
                "id": None,
                "username": username,
                "display_name": display_name,
                "password_hash": password_hash,
                "email": email,
                "developer": None}
            
        create("accounts", addons)
                           
            

    
    
    return dumps(response)
    
    
def login_check(ent_username, ent_password, ip):
    
    response = [{"is_dev": False}, 200]
    
    ip_check = read("ip_attempts", "ip", ip)
    
    if not ip_check:
        addons = {"ip": ip, "attempts": 4}
        create("ip_attempts", addons)
        attempts = addons["attempts"]
        
    else:
        attempts = ip_check["attempts"]
    
    if not attempts:
        raise AttemptLimit()
    
    else:
        addons = [
            ("ip_attempts", "attempts", attempts - 1, "ip", ip)
        ]
        update(addons)
    
    ent_username = ent_username.lower()
    username_exists = read("accounts", "username", ent_username)
    

    if not username_exists:
        raise InvalidCredentials()
              
    password_hash = username_exists["password_hash"]
    is_dev = username_exists["developer"]
    verified_pass = verify_pass_otp(ent_password, password_hash)
            
    if not verified_pass:
        raise InvalidCredentials()
    
    if verified_pass and is_dev:
        response[0]["is_dev"] = True
        
        token = get_token()()   #Why double (), first func returns lambda, second one returns the token
        token_hash = token_hashing(token)

        cookie = make_response("Token created")
                    
        cookie.set_cookie(
                    key="token",
                    value=token_hash,
                    max_age=864000,
                    path="/",
                    secure=True,
                    httponly=True,
                    samesite="Strict"
        )

        addons = {"token_hash": token_hash,
                        "expires_at": datetime.now() + timedelta(minutes=14400)}
                    
        create("login_tokens", addons)         
    
    return dumps(response)  


def forgot_password_check(email_id):
    
    response = [{"otp_sent": False}, 201]
    email = email_id["email"]
    
    user = read("accounts", "email", email)
    
    
    if not user:
        raise InvalidCredentials()
    
    else:
        
        result = read("verification_codes", "email", email)
        print(result["resends"])

        if not result["attempts"]:
            raise AttemptLimit()                
        if result["resends"] == 0:
            raise ResendLimit()
        
        otp = get_otp()
        otp_hash = pass_otp_hashing(otp)
                
        send_email(otp, email)
        
        response[0]["otp_sent"] = True
        
                    
        addons = [
                ("verification_codes",
                "expires_at",
                datetime.now() + timedelta(minutes=10),
                "email",
                email
                ),
                ("verification_codes",
                "code_hash",
                otp_hash,
                "email",
                email
                ),
                ("verification_codes",
                "resends",
                result["resends"] - 1,
                "email",
                email
                )
                ]
        
        
        update(addons)
        
    return dumps(response)
        
        
def reset_password_check(email, ent_code, ent_pass, rep_ent_pass):
    
    response = [{}, 200]
    
    valid_pass = pass_check(ent_pass)
    
    if not valid_pass or ent_pass == rep_ent_pass:
        raise DisqualifiedInput()
    
        
    result = read("verification_codes", "email", email)
    user = read("accounts", "email", email)
    
    attempt_limit = result["attempts"]
    otp_hash = result["code_hash"]
    resend_no = result["resends"]
    code_expired = False
    
    if resend_no == 0:
        raise ResendLimit()
    
    current_time = datetime.now()
    expiry_time = datetime.fromisoformat(result["expires_at"])
    
    
    if current_time > expiry_time:
        code_expired = True
        raise ExpiredVerificationCode
        
    if not attempt_limit:
        raise AttemptLimit()
        

    verified = verify_pass_otp(ent_code, otp_hash)
        
    if verified:
            
        ent_pass_hash = pass_otp_hashing(ent_pass)
            
        addons = [
            ("accounts", "password_hash", ent_pass_hash, "email", email)
        ]
        
        update(addons)
            
        response = make_response("Password reset")
        response.delete_cookie("auth_token")
        
        if user["developer"]: 
            delete("login_tokens", "email", email)
            
            
    else:
        raise InvalidVerificationCode()
        
        
    return response


def logout_check():
                
    response = [{}, 200]
    
    response = make_response("Logged out")
    response.delete_cookie("auth_token")
    
    return dumps(response)