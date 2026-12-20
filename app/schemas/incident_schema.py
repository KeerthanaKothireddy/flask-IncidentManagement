from marshmallow import Schema,fields,validate,pre_load


class IncidentCreateSchema(Schema):
    title = fields.Str(required=True,validate=validate.Length(min=1))
    description = fields.Str(required=True,validate=validate.Length(min=1))
    priority = fields.Str(
        load_default="MEDIUM",
        validate=validate.OneOf([
            "LOW",
            "MEDIUM",
            "HIGH",
            "CRITICAL"
        ])
    )

    @pre_load
    def clean_data(self, data, **kwargs):
        if isinstance(data, dict):
            data = data.copy()
            for field in ("title", "description"):
                if isinstance(data.get(field), str):
                    data[field] = data[field].strip()
            if isinstance(data.get("priority"), str):
                data["priority"] = data["priority"].upper()
        return data


class IncidentCreateResponseSchema(Schema):
    id = fields.Int()
    ticket_number = fields.Str()
    title = fields.Str()
    description = fields.Str()
    priority = fields.Str()
    status = fields.Str()
    created_by = fields.Int()
    sla_due_at = fields.DateTime(allow_none=True)
    created_at = fields.DateTime()


class IncidentListItemSchema(Schema):
    id = fields.Int()
    ticket_number = fields.Str()
    title = fields.Str()
    priority = fields.Str()
    status = fields.Str()
    created_at = fields.DateTime()


class PaginationSchema(Schema):
    page = fields.Int()
    per_page = fields.Int()
    total_items = fields.Int()
    total_pages = fields.Int()


class IncidentListResponseSchema(Schema):
    incidents = fields.List(fields.Nested(IncidentListItemSchema))
    pagination = fields.Nested(PaginationSchema)


class IncidentDetailResponseSchema(Schema):
    id = fields.Int()
    ticket_number = fields.Str()
    title = fields.Str()
    description = fields.Str()
    priority = fields.Str()
    status = fields.Str()
    created_by = fields.Int()
    assigned_to = fields.Int(allow_none=True)
    assigned_team = fields.Int(allow_none=True)
    sla_due_at = fields.DateTime(allow_none=True)
    sla_status = fields.Str(allow_none=True)
    created_at = fields.DateTime()
    updated_at = fields.DateTime()


class IncidentAssignSchema(Schema):
    team_id = fields.Int(required=True,validate=validate.Range(min=1))
    engineer_id = fields.Int(required=True,validate=validate.Range(min=1))


class IncidentAssignResponseSchema(Schema):
    message = fields.Str()
    ticket_number = fields.Str()
    status = fields.Str()
    assigned_team = fields.Int(allow_none=True)
    assigned_to = fields.Int(allow_none=True)


class IncidentStatusUpdateSchema(Schema):
    status = fields.Str(
        required=True,
        validate=validate.OneOf([
            "ASSIGNED",
            "IN_PROGRESS",
            "ON_HOLD",
            "RESOLVED",
            "CLOSED"
        ])
    )

    @pre_load
    def normalize_status(self, data, **kwargs):
        if isinstance(data, dict):
            data = data.copy()
            if isinstance(data.get("status"), str):
                data["status"] = data["status"].upper()
        return data


class IncidentStatusResponseSchema(Schema):
    message = fields.Str()
    ticket_number = fields.Str()
    status = fields.Str()


class IncidentQuerySchema(Schema):
    status = fields.Str(load_default=None,allow_none=True)
    priority = fields.Str(
        load_default=None,
        allow_none=True,
        validate=validate.OneOf([
            "LOW",
            "MEDIUM",
            "HIGH",
            "CRITICAL"
        ])
    )
    page = fields.Int(load_default=1,validate=validate.Range(min=1))
    per_page = fields.Int(load_default=10,validate=validate.Range(min=1, max=100))

    @pre_load
    def normalize_filters(self, data, **kwargs):
        if isinstance(data, dict):
            data = data.copy()
            for field in ("status", "priority"):
                if isinstance(data.get(field), str):
                    data[field] = data[field].upper()

        return data