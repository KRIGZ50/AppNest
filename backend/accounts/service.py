import string
from queries import create, read, delete, update
from security import pass_hashing, token_hashing, verify_token, verify_pass, get_token, get_otp
from errors import EmailTaken, NameTaken, EmailUnverified, ExpiredToken, InvalidCredentials, InvalidVerificationCode, DisqualifiedInput, AttemptLimit
from mailer import send_email
from datetime import datetime, timedelta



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
        raise AttemptLimit
    
    else:
        
        otp = get_otp()
        send_email(otp, email)
        
        if not result:
            
            addons = {
                        "id": None,
                        "expires_at": datetime.now() + timedelta(minutes=10),
                        "email": email,
                        "resends": 3,
                        "banned": "No"
                     }   
            create("verification_codes", addons)
            
        else:
            
            resend_no = read("verification_codes", "email", email)
            
            addons = [("verification_codes",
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
                ban = ("verification_codes", "banned", "yes", "email", email)
                addons.append(ban)
            
            update(addons)
        

    
def register(username, password, email, code):
    pass