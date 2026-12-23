from flask import Blueprint, request
from service import signup_code_send, register_check, login_check, forgot_password_check, reset_password_check
from json import dump


accounts_bp = Blueprint("accounts", __name__, url_prefix="/accounts")


@accounts_bp.route("get_signup_code", methods = ["POST"])
def signup_code():
    
    data = request.get_json()
    
    username = data.get("username")
    password = data.get("password") 
    email = data.get("email")
    
    response = signup_code_send(username, password, email)
    
    return response
    
    
@accounts_bp.route("register", methods = ['POST'])
def register():
    
    data = request.get_json()
        
    username = data.get("username")
    password = data.get("password") 
    email = data.get("email")
    ent_code = data.get("ent_code")
    
    response = register_check(username, password, email, ent_code)
    
    return response
    
    
       
@accounts_bp.route("login", methods = ['POST'])
def login():
    
    data = request.get_json()
    
    ent_username = data["ent_username"]
    ent_password = data["ent_password"]
    ip = request.remote_addr
    
    verified, is_dev = login_check(ent_username, ent_password, ip)
    
    
    if verified:
        response = {"verified": True, "is_dev": False}
        
        if is_dev:
            response = {"verified": True, "is_dev": True}
            
    return dump(response)


@accounts_bp.route("forgot password", methods = ['POST'])
def forgot_password():
    
    email = request.get_json("email")
    forgot_password_check(email)
    

@accounts_bp.route("reset password", methods = ['POST'])
def reset_password():
    
    input = request.get_json()
    
    email = input["email"]
    ent_code = input["ent_code"]
    ent_pass = input["ent_pass"]
    rep_ent_pass = input["rep_ent_pass"]
    
    response = reset_password_check(email, ent_code, ent_pass, rep_ent_pass)
    
    return response