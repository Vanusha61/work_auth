from pydantic import BaseModel, EmailStr, field_validator, Field, model_validator
import re

class User(BaseModel):

    first_name: str = Field(..., min_length=1, max_length=50)
    last_name: str = Field(..., min_length=1, max_length=50)
    email: EmailStr
    password: str = Field(..., min_length=8, max_length=50, description="Пароль от 8 символов")
    last_password: str = Field(..., min_length=8, max_length=50)

    @field_validator("first_name", "last_name")
    def first_name_last_validator(cls, v: str):
        if not v.strip():
            raise ValueError("Поле не может быть пустым")
        if any(char.isdigit() for char in v):
            raise ValueError("Поле не должно содержать цифр")
        if not v[0].isupper():
            raise ValueError("Первая буква должна быть заглавной")
        return v

    @field_validator("password")
    def password_validator(cls, v: str):
        if not re.search(r"\d", v):
            raise ValueError("Пароль должен содержать хотя бы одну цифру")

        if not re.search(r"[A-Z]", v):
            raise ValueError("Пароль должен содержать хотя бы одну заглавную букву")

        if not re.search(r"[!@#$%^&*()_+\-=\[\]{};':\"\\|,.<>\/?]", v):
            raise ValueError("Пароль должен содержать хотя бы один спецсимвол")

        return v

    @model_validator(mode="after")
    def passwords_match(self):
        if self.password != self.last_password:
            raise ValueError("Пароли не совпадают")
        return self

class UserResponse(BaseModel):
    id: int
    first_name: str
    last_name: str
    email: str
    is_active: bool

class UserAuth(BaseModel):

    email: EmailStr
    password: str


class UserGet(BaseModel):
    user_id: int

class UserGetResponse(BaseModel):
    id: int
    first_name: str
    last_name: str
    email: str


class UserUpdate(BaseModel):
    first_name: str = Field(..., min_length=1, max_length=50)
    last_name: str = Field(..., min_length=1, max_length=50)
    email: EmailStr
    password: str = Field(..., min_length=8, max_length=50)
    is_active: bool = Field(default=True)

    @field_validator("first_name", "last_name")
    def first_name_last_validator(cls, v: str):
        if not v.strip():
            raise ValueError("Поле не может быть пустым")
        if any(char.isdigit() for char in v):
            raise ValueError("Поле не должно содержать цифр")
        if not v[0].isupper():
            raise ValueError("Первая буква должна быть заглавной")
        return v

    @field_validator("password")
    def password_validator(cls, v: str):
        if not re.search(r"\d", v):
            raise ValueError("Пароль должен содержать хотя бы одну цифру")

        if not re.search(r"[A-Z]", v):
            raise ValueError("Пароль должен содержать хотя бы одну заглавную букву")

        if not re.search(r"[!@#$%^&*()_+\-=\[\]{};':\"\\|,.<>\/?]", v):
            raise ValueError("Пароль должен содержать хотя бы один спецсимвол")

        return v

class UserUpdateResponse(BaseModel):
    first_name: str
    last_name: str
    email: str
