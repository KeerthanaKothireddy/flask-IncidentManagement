from marshmallow import Schema, fields


class AuditLogResponseSchema(Schema):
    id = fields.Int()
    incident_id = fields.Int()
    action = fields.Str()
    old_value = fields.Str(allow_none=True)
    new_value = fields.Str(allow_none=True)
    changed_by = fields.Int()
    created_at = fields.DateTime()