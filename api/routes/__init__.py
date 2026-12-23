from flask_smorest import Api
from api.routes.health_route import blp as health_blp
from api.routes.auth_route import blp as auth_blp


def register_routes(api: Api) -> None:
    api.register_blueprint(health_blp)
    api.register_blueprint(auth_blp)