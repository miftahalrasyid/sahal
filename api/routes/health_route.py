from flask.views import MethodView
from flask_smorest import Blueprint

blp = Blueprint("health",__name__, url_prefix="/api/v1/health", description = "Health check endpoints")


@blp.route("/")
class HealthCheck(MethodView):
    def get(self):
        return {"status": "ok"},200


