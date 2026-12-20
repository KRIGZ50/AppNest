from flask import Blueprint, request
from service import signup_code_send

accounts_bp = Blueprint("accounts", __name__, url_prefix="/accounts")


@accounts_bp.route("get_signup_code", methods = ["POST"])
def signup_code():
    
    data = request.get_json()
    
    username = data.get("username")
    password = data.get("password") 
    email = data.get("email")
    
    signup_code_send(username, password, email)
    
    
    
@accounts_bp.route("register", methods = ['POST'])
def register():
    pass