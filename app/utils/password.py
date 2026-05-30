from passlib.context import CryptContext


class PasswordHandler:
    _context = CryptContext(schemes=["argon2"], deprecated="auto")

    @classmethod
    def hash(cls, plain_password: str) -> str:
        return cls._context.hash(plain_password)

    @classmethod
    def verify(cls, plain_password: str, hashed_password: str) -> bool:
        return cls._context.verify(plain_password, hashed_password)