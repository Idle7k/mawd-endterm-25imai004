import hashlib
import secrets

from fastapi import FastAPI, HTTPException

app = FastAPI()
Iterations = 79000

def hash_password(password):
    salt = secrets.token_bytes(16)
    password_hash = hashlib.pbkdf2_hmac("sha256", password.encode("utf-8"), salt,Iterations)

    return salt.hex(), password_hash.hex()

def verify_password(password, saved):
    stored_salt, stored_hash = saved
    salt = bytes.fromhex(stored_salt)
    calculated_hash = hashlib.pbkdf2_hmac("sha256",password.encode("utf-8"),salt,Iterations)

    return secrets.compare_digest(calculated_hash.hex(),stored_hash)

# 1. Storing a has instead of the real password text is to secure the apssword so incase of a breach the password isn't leaded directly.
# 2. A random salt makes sure that the password hash is of the same length and prevents the use of precomputed hashes.

