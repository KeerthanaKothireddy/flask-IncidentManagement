from marshmallow import Schema, fields, validate


class CommentCreateSchema(Schema):
    message = fields.Str(required=True,validate=validate.Length(min=1))
    comment_type = fields.Str(
        load_default="PUBLIC",
        validate=validate.OneOf([
            "PUBLIC",
            "INTERNAL"
        ])
    )


class CommentResponseSchema(Schema):
    id = fields.Int()
    incident_id = fields.Int()
    user_id = fields.Int()
    message = fields.Str()
    comment_type = fields.Str()
    created_at = fields.DateTime()