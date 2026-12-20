from marshmallow import Schema, fields, validate, pre_load

class UserCreateSchema(Schema):
    name = fields.Str(required=True,validate=validate.Length(min=1, max=100))
    email = fields.Email(required=True)
    password = fields.Str(required=True,load_only=True,validate=validate.Length(min=8))
    role = fields.Str(required=True)
    team_id = fields.Int(allow_none=True,load_default=None)

    @pre_load
    def clean_data(self, data, **kwargs):
        if isinstance(data, dict):
            data = data.copy()
            for field in ("name", "email", "role"):
                if isinstance(data.get(field), str):
                    data[field] = data[field].strip()
        return data


class UserResponseSchema(Schema):
    id = fields.Int(dump_only=True)
    name = fields.Str()
    email = fields.Email()
    role = fields.Str()
    team_id = fields.Int(allow_none=True)