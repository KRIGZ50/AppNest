import bcrypt
import hashlib
import hmac
import secrets

####        HASHING       ####

def pass_otp_hashing(password):
    
    hashed = bcrypt.hashpw(password.encode(), bcrypt.gensalt())
    return hashed

def token_hashing(token):
    
    hashed = hashlib.sha256(token.encode()).hexdigest()
    return hashed


####    COMPARING     ####

def verify_pass_otp(value, stored_hash):
    return bcrypt.checkpw(value.encode(), stored_hash)   
        
        
def verify_token(token, stored_hash):
    
    return hmac.compare_digest(
        hashlib.sha256(token.encode()).hexdigest(),
        stored_hash
    )
    
    
#### TOKEN GENERATION  ####

def get_token():
    return  lambda: secrets.token_urlsafe(32)   

def get_otp():
    return f"{secrets.randbelow(100_000_000):08d}"   