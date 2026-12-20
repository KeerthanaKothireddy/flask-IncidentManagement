from flask import jsonify, request
from flask_jwt_extended import jwt_required, get_jwt_identity
from app.decorators import roles_required
from app.services import incident_service
from app.extensions import db
from app.exceptions import BadRequestError
from flask_smorest import Blueprint
from app.schemas.incident_schema import (
    IncidentCreateSchema,
    IncidentCreateResponseSchema,
    IncidentListResponseSchema,
    IncidentDetailResponseSchema,
    IncidentAssignSchema,
    IncidentAssignResponseSchema,
    IncidentStatusUpdateSchema,
    IncidentStatusResponseSchema,
    IncidentQuerySchema
)
from app.schemas.comment_schema import CommentCreateSchema,CommentResponseSchema
from app.schemas.auditlog_schema import AuditLogResponseSchema


incident_bp = Blueprint("incidents",__name__)

@incident_bp.route("/create",methods=["POST"])
@incident_bp.doc(security=[{"BearerAuth": []}])
@incident_bp.arguments(IncidentCreateSchema)
@incident_bp.response(201, IncidentCreateResponseSchema)
@jwt_required()
def create_incident(data):
    user_id = int(get_jwt_identity())
    incident = incident_service.create_incident(data,user_id)
    return incident


@incident_bp.route("",methods=["GET"])
@incident_bp.doc(security=[{"BearerAuth": []}])
@incident_bp.arguments(IncidentQuerySchema,location="query")
@incident_bp.response(200,IncidentListResponseSchema)
@jwt_required()
def get_incidents(query_params):
    user_id = int(get_jwt_identity())
    pagination = incident_service.get_incidents(
        user_id=user_id,
        status=query_params.get("status"),
        priority=query_params.get("priority"),
        page=query_params["page"],
        per_page=query_params["per_page"]
    )
    return {
        "incidents": pagination.items,
        "pagination": {
            "page": pagination.page,
            "per_page": pagination.per_page,
            "total_items": pagination.total,
            "total_pages": pagination.pages
        }
    }


@incident_bp.route("/<int:incident_id>",methods=["GET"])
@incident_bp.doc(security=[{"BearerAuth": []}])
@incident_bp.response(200,IncidentDetailResponseSchema)
@jwt_required()
def get_incident(incident_id):
    user_id = int(get_jwt_identity())
    incident = incident_service.get_incident_by_id(incident_id,user_id)

    return {
        "id": incident.id,
        "ticket_number": incident.ticket_number,
        "title": incident.title,
        "description": incident.description,
        "priority": incident.priority,
        "status": incident.status,
        "created_by": incident.created_by,
        "assigned_to": incident.assigned_to,
        "assigned_team": incident.assigned_team,
        "sla_due_at": incident.sla_due_at,
        "sla_status": incident_service.get_sla_status(incident),
        "created_at": incident.created_at,
        "updated_at": incident.updated_at
    }


@incident_bp.route("/<int:incident_id>",methods=["PATCH"])
@incident_bp.doc(security=[{"BearerAuth": []}])
@incident_bp.arguments(IncidentAssignSchema)
@incident_bp.response(200,IncidentAssignResponseSchema)
@jwt_required()
@roles_required("SUPPORT_ENGINEER","ADMIN")
def assign_incident(data,incident_id):
    user_id = int(get_jwt_identity())
    incident = incident_service.assign_incident(
        incident_id=incident_id,
        team_id=data["team_id"],
        engineer_id=data["engineer_id"],
        changed_by=user_id
    )

    return {
        "message": "Incident assigned successfully",
        "ticket_number": incident.ticket_number,
        "status": incident.status,
        "assigned_team": incident.assigned_team,
        "assigned_to": incident.assigned_to
    }


@incident_bp.route("/<int:incident_id>/status",methods=["PATCH"])
@incident_bp.doc(security=[{"BearerAuth": []}])
@incident_bp.arguments(IncidentStatusUpdateSchema)
@incident_bp.response(200,IncidentStatusResponseSchema)
@jwt_required()
@roles_required("SUPPORT_ENGINEER","ADMIN")
def update_incident_status(data,incident_id):
    user_id = int(get_jwt_identity())
    incident = incident_service.incident_update_status(
        incident_id=incident_id,
        new_status=data["status"],
        changed_by=user_id
    )
    return {
        "message": "Incident status updated",
        "ticket_number": incident.ticket_number,
        "status": incident.status
    }


@incident_bp.route("/<int:incident_id>/comments",methods=["POST"])
@incident_bp.doc(security=[{"BearerAuth": []}])
@incident_bp.arguments(CommentCreateSchema)
@incident_bp.response(201,CommentResponseSchema)
@jwt_required()
def create_incident_comment(data, incident_id):
    user_id = int(get_jwt_identity())
    comment = incident_service.create_incident_comment(
        incident_id=incident_id,
        user_id=user_id,
        data=data
    )
    return comment


@incident_bp.route("/<int:incident_id>/comments",methods=["GET"])
@incident_bp.doc(security=[{"BearerAuth": []}])
@incident_bp.response(200,CommentResponseSchema(many=True))
@jwt_required()
def get_incident_comments(incident_id):
    user_id = int(get_jwt_identity())
    comments = incident_service.get_incident_comments(incident_id,user_id)
    return comments


@incident_bp.route("/<int:incident_id>/history",methods=["GET"])
@incident_bp.doc(security=[{"BearerAuth": []}])
@incident_bp.response(200,AuditLogResponseSchema(many=True))
@jwt_required()
def get_incident_history(incident_id):
    user_id = int(get_jwt_identity())
    history = incident_service.get_incident_history(incident_id,user_id)
    return history