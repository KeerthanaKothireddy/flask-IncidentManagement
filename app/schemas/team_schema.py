from marshmallow import Schema, fields, validate, pre_load


class TeamCreateSchema(Schema):
    name = fields.Str(required=True,validate=validate.Length(min=1, max=100))
    description = fields.Str(allow_none=True,load_default=None)

    @pre_load
    def strip_name(self, data, **kwargs):
        if isinstance(data, dict):
            data = data.copy()
            if isinstance(data.get("name"), str):
                data["name"] = data["name"].strip()
        return data


class TeamResponseSchema(Schema):
    id = fields.Int(dump_only=True)
    name = fields.Str()
    description = fields.Str(allow_none=True)