from passlib.context import CryptContext

pwd_context = CryptContext(schemes=['bcrypt'], deprecated='auto')

def hash_password(password: str) -> str:

    pwd_bytes = password.encode("utf-8")[:72].decode("utf-8", "ignore")

    return pwd_context.hash(pwd_bytes)

def verify_password(plain_password: str, hashed_password: str) -> bool:

    pwd_bytes = plain_password.encode("utf-8")[:72].decode("utf-8", "ignore")
    return pwd_context.verify(pwd_bytes, hashed_password)