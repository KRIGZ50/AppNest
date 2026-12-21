from flask import Blueprint, request
from service import signup_code_send, register_check, login_check
from json import dump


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
    
    data = request.get_json()
        
    username = data.get("username")
    password = data.get("password") 
    email = data.get("email")
    ent_code = data.get("ent_code")
    
    register_check(username, password, email, ent_code)
    
    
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