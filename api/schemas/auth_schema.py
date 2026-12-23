from marshmallow import Schema, fields, validate, pre_load
from api.models.user_model import UserRole
from api.utils.sanitizers import canonicalize_email

class RegisterSchema(Schema):
    email = fields.Email(required=True)
    password = fields.String(required=True, load_only=True, validate=validate.Length(min=8))
    role = fields.String(
        load_default=UserRole.USER.value,
        validate=validate.OneOf([role.value for role in UserRole]),
    )

    @pre_load
    def normalize_input(self, data, **kwargs):
        if isinstance(data, dict) and isinstance(data.get("email"), str):
            data["email"] = canonicalize_email(data["email"])
        return data

class LoginSchema(Schema):
    email = fields.Email(required=True)
    password = fields.String(required=True, load_only=True)

    @pre_load
    def normalize_input(self, data, **kwargs):
        if isinstance(data, dict) and isinstance(data.get("email"), str):
            data["email"] = canonicalize_email(data["email"])
        return data

class ForgotPasswordSchema(Schema):
    email = fields.Email(required=True, metadata={"example": "user@sahal.com"})

    @pre_load
    def normalize_input(self, data, **kwargs):
        if isinstance(data, dict) and isinstance(data.get("email"), str):
            data["email"] = canonicalize_email(data["email"])
        return data

class ResetPasswordSchema(Schema):
    token = fields.String(required=True)
    new_password = fields.String(required=True, load_only=True, validate=validate.Length(min=8))


class VerifyEmailSchema(Schema):
    token = fields.String(required=True)

class TokenResponseSchema(Schema):
    access_token = fields.String()
    refresh_token = fields.String()

class RefreshResponseSchema(Schema):
    access_token = fields.String()

class MessageResponseSchema(Schema):
    message = fields.String()
