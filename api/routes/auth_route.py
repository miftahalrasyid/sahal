from flask.views import MethodView
from flask_smorest import Blueprint, abort
from flask_jwt_extended import (
    create_access_token,
    get_jwt,
    get_jwt_identity,
    jwt_required,
)
from api.schemas.auth_schema import (
    RegisterSchema,
    LoginSchema,
    VerifyEmailSchema,
    TokenResponseSchema,
    ForgotPasswordSchema,
    ResetPasswordSchema,
    RefreshResponseSchema,
    MessageResponseSchema,
)
from api.services.auth_service import (
    register_user,
    verify_user_email,
    authenticate_user,
    revoke_token,
    request_password_reset,
    reset_user_password,
    AuthError,
)

blp = Blueprint("auth", __name__, url_prefix="/api/v1/auth", description="Authentication endpoints")

@blp.route("/register")
class Register(MethodView):
    @blp.arguments(RegisterSchema)
    @blp.response(201, MessageResponseSchema)
    def post(self, user_data):
        try:
            register_user(
                email=user_data["email"],
                password=user_data["password"],
                role=user_data["role"],
            )
            return {"message": "User registered successfully. Please check your email to verify your account."}
        except AuthError as err:
            abort(err.status_code, message=err.message)

@blp.route("/verify-email")
class VerifyEmail(MethodView):
    @blp.arguments(VerifyEmailSchema, location="query")
    @blp.response(200, MessageResponseSchema)
    def get(self, args):
        try:
            verify_user_email(args["token"])
            return {"message": "Email verified successfully."}
        except AuthError as err:
            abort(err.status_code, message=err.message)

@blp.route("/login")
class Login(MethodView):
    @blp.arguments(
        LoginSchema,
        examples={
            "admin": {
                "summary": "Default Admin Account",
                "value": {"email": "admin@sahal.com", "password": "Admin1234!"},
            },
            "user": {
                "summary": "Default Regular User Account",
                "value": {"email": "user@sahal.com", "password": "User1234!"},
            },
        },
    )
    @blp.response(200, TokenResponseSchema)
    def post(self, credentials):
        try:
            return authenticate_user(
                email=credentials["email"],
                password=credentials["password"],
            )
        except AuthError as err:
            abort(err.status_code, message=err.message)

@blp.route("/refresh")
class Refresh(MethodView):
    @jwt_required(refresh=True)
    @blp.response(200, RefreshResponseSchema)
    def post(self):
        current_user_id = get_jwt_identity()
        claims = {"role": get_jwt().get("role")}
        new_access_token = create_access_token(identity=current_user_id, additional_claims=claims)
        return {"access_token": new_access_token}

@blp.route("/logout")
class Logout(MethodView):
    @jwt_required(verify_type=False)
    @blp.response(200, MessageResponseSchema)
    def post(self):
        jti = get_jwt()["jti"]
        revoke_token(jti)
        return {"message": "Successfully logged out."}

@blp.route("/forgot-password")
class ForgotPassword(MethodView):
    @blp.arguments(ForgotPasswordSchema)
    @blp.response(200, MessageResponseSchema)
    def post(self, data):
        request_password_reset(data["email"])
        return {"message": "If an account with that email exists, a password reset link has been sent."}

@blp.route("/reset-password")
class ResetPassword(MethodView):
    @blp.arguments(ResetPasswordSchema)
    @blp.response(200, MessageResponseSchema)
    def post(self, data):
        try:
            reset_user_password(data["token"], data["new_password"])
            return {"message": "Password has been reset successfully."}
        except AuthError as err:
            abort(err.status_code, message=err.message)

