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
    TokenResponseSchema,
    RefreshResponseSchema,
    MessageResponseSchema,
)
from api.services.auth_service import register_user, authenticate_user, AuthError

blp = Blueprint("auth", __name__, url_prefix="/api/v1/auth", description="Authentication endpoints")

TOKEN_BLOCKLIST = set()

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
            return {"message": "User registered successfully."}
        except AuthError as err:
            abort(err.status_code, message=err.message)

@blp.route("/login")
class Login(MethodView):
    @blp.arguments(LoginSchema)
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
        TOKEN_BLOCKLIST.add(jti)
        return {"message": "Successfully logged out."}
