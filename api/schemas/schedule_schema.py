from marshmallow import Schema, fields
from flask_smorest.fields import Upload

class ScheduleUploadSchema(Schema):
    image = Upload(required=True)

class ScheduleRowSchema(Schema):
    no = fields.String()
    nama = fields.String()
    hal = fields.String()
    no_surah = fields.String()
    surah = fields.String()
    ayat = fields.String()
    ket = fields.String()

class ScheduleImportResponseSchema(Schema):
    title = fields.String()
    headers = fields.List(fields.String())
    count = fields.Integer()
    rows = fields.List(fields.Dict())

