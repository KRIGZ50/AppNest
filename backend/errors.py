from http import HTTPStatus
from flask import jsonify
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

class ResendLimit(AppError):
    status_code = 429
    error_msg = "Maximum number of OTP requests"


def specific_error_handler(error):

    error_data = {
        "status_code": error.status_code,
        "error": error.error_msg
    }
    
    with open(LOG_FILE, "a", encoding="utf-8") as log_file:
            traceback.print_exception(
                type(error),
                error,
                error.__traceback__,
                file=log_file
            )

    return jsonify(error_data), error.status_code



def unexpected_error_handler(error):

    if isinstance(error, HTTPException):
        
        return jsonify({
            "status_code": error.code,
            "error": error.description
        }), error.code


    with open(LOG_FILE, "a", encoding="utf-8") as log_file:
        traceback.print_exception(
            type(error),
            error,
            error.__traceback__,
            file=log_file
        )

    return jsonify({
        "status_code": 500,
        "error": "Something Went Wrong!"
    }), 500