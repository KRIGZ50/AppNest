from http import HTTPStatus
from json import dumps
import traceback
from werkzeug.exceptions  import HTTPException

from pathlib import Path
LOG_FILE = Path(__file__).resolve().parent.parent / "app.log"



class AppError(Exception):
    status_code = None
    error_msg = None
    
    
class EmailTaken(AppError):
    status_code = 409
    error_msg = "Email taken! Try another Email address"  

class NameTaken(AppError):
    status_code = 409
    error_msg = "Username exists"
    
class EmailUnverified(AppError):
    status_code = 403
    error_msg = "Email Not verified"

class ExpiredToken(AppError):
    error_msg = "Token Expired"
    
class InvalidCredentials(AppError):
    status_code = 401
    error_msg = "Invalid Username or Password"
    
class InvalidVerificationCode(AppError):
    status_code = 400
    error_msg = "Invalid or expired verification code"
        
        
class DisqualifiedInput(AppError):
    status_code = 400
    error_msg = "Password must be at least 8 characters and include a number and a special character"
    
    
class AttemptLimit(AppError):
    status_code = 409
    error_msg = "Too many attempts"
    
    
class ExpiredVerificationCode(AppError):
    status_code = 410
    error_msg = "Expired verification code"
    
    
class ValidationError(AppError):
    status_code = 553
    error_msg = "Malformed Email Address"



def specific_error_handler(error):
    
    error_data = {"status code": error.status_code, "error msg": error.error_msg}
    return dumps(error_data)

def unexpected_error_handler(error):
    
    if isinstance(error, HTTPException):
        return error
    
    with open(LOG_FILE, "a", encoding="utf-8") as log_file:
        traceback.print_exception(
        type(error),
        error,
        error.__traceback__,
        file=log_file
    )
        
    error_data = {"status code": 500, "error_msg": "Something Went Wrong!"}
    return dumps(error_data)