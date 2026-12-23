from marshmallow import Schema, fields, validate, pre_load
from api.utils.sanitizers import canonicalize_email

class RegisterSchema(Schema):
    email = fields.Email(required=True)
    password = fields.String(required=True, load_only=True, validate=validate.Length(min=8))
    role = fields.String(load_default="user", validate=validate.OneOf(["user", "seller", "admin"]))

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

class TokenResponseSchema(Schema):
    access_token = fields.String()
    refresh_token = fields.String()

class RefreshResponseSchema(Schema):
    access_token = fields.String()

class MessageResponseSchema(Schema):
    message = fields.String()
