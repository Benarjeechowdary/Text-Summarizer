from pwdlib import PasswordHash

pwd_context=PasswordHash.recommended()

class Hashing:
    def hash_password(password:str):
        return pwd_context.hash(password)
    
    def verify_password(plain_password,hash_password):
        return pwd_context.verify(plain_password,hash_password)