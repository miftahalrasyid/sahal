from flask.views import MethodView
from flask_smorest import Blueprint, abort
from flask_jwt_extended import jwt_required
from api.schemas.schedule_schema import ScheduleUploadSchema, ScheduleImportResponseSchema
from api.services.schedule_service import parse_schedule_image, ScheduleImportError

blp = Blueprint("schedules", __name__, url_prefix="/api/v1/schedules", description="Tahsin schedule endpoints")

ALLOWED_MIME_TYPES = {"image/png", "image/jpeg", "image/webp"}

@blp.route("/import-image")
class ImportScheduleImage(MethodView):
    @blp.doc(security=[{"BearerAuth": []}])
    @jwt_required()
    @blp.arguments(ScheduleUploadSchema, location="files")
    @blp.response(200, ScheduleImportResponseSchema)
    def post(self, files):
        uploaded_file = files["image"]

        if uploaded_file.mimetype not in ALLOWED_MIME_TYPES:
            abort(415, message="Unsupported file type. Upload a PNG, JPEG, or WebP image.")

        try:
            return parse_schedule_image(uploaded_file.read())
        except ScheduleImportError as err:
            abort(err.status_code, message=err.message)
