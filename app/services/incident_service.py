from datetime import datetime, timezone, timedelta

from app.extensions import db
from app.exceptions import BadRequestError,NotFoundError,ForbiddenError
from app.models.incident import Incident
from app.models.user import User
from app.models.team import Team
from app.models.comment import Comment
from app.models.auditlog import AuditLog


ALLOWED_PRIORITIES = {
    "LOW",
    "MEDIUM",
    "HIGH",
    "CRITICAL"
}

ALLOWED_STATUS_TRANSITIONS = {
    "OPEN": [ "ASSIGNED" ],
    "ASSIGNED": [ "IN_PROGRESS" ],
    "IN_PROGRESS": [ "ON_HOLD", "RESOLVED"],
    "ON_HOLD": [ "IN_PROGRESS"],
    "RESOLVED": ["CLOSED"],
    "CLOSED" :[]
}

SLA_HOURS ={
    "CRITICAL": 2,
    "HIGH": 4,
    "MEDIUM": 8,
    "LOW": 24
}

def calculate_sla_due_at(priority):
    hours = SLA_HOURS[priority]
    return datetime.now(timezone.utc) + timedelta(hours=hours)

def get_sla_status(incident):
    if not incident.sla_due_at:
        return None
    now = datetime.now(timezone.utc)

    if incident.resolved_at:
        if incident.resolved_at <= incident.sla_due_at:
            return "MET"
        return "BREACHED"

    if now > incident.sla_due_at:
        return "BREACHED"
    return "ON_TRACK"


def create_incident(data, user_id):
    if not data:
        raise BadRequestError("Request body is required")

    title = data.get("title")
    description = data.get("description")
    priority = data.get("priority","MEDIUM")

    if not title or not title.strip():
        raise BadRequestError("title is required")

    if not description or not description.strip():
        raise BadRequestError("Description is required")

    priority = priority.upper()
    if priority not in ALLOWED_PRIORITIES:
        raise BadRequestError("Invalid Priority")

    user = db.session.get(User,user_id)

    if user is None:
        raise NotFoundError("User not found")

    incident = Incident(
        ticket_number = "TEMP",
        title = title.strip(),
        description = description.strip(),
        priority = priority,
        status="OPEN",
        created_by = user_id,
        sla_due_at = calculate_sla_due_at(priority)
    )

    try:
        db.session.add(incident)
        db.session.flush()
        incident.ticket_number = f"INC{incident.id:06d}"
        audit_log = AuditLog(
            incident_id = incident.id,
            action="INCIDENT_CREATED",
            old_value=None,
            new_value="OPEN",
            changed_by=user_id
        )
        db.session.add(audit_log)
        db.session.commit()
        return incident
    except Exception:
        db.session.rollback()
        raise


def get_incident_by_id(incident_id,user_id):

    user = db.session.get(User,user_id)
    if user is None:
        raise NotFoundError("User not found")

    incident = db.session.get(Incident,incident_id)
    if incident is None:
        raise NotFoundError("Incident not found")

    if (user.role == "EMPLOYEE" and incident.created_by != user_id):
        raise ForbiddenError("You are not authorized to view this incident")

    return incident

def get_incidents(user_id,status=None,priority=None,page=1,per_page=10):
    user = db.session.get(User,user_id)
    if user is None:
        raise NotFoundError("User not found")

    query = Incident.query
    if user.role == "EMPLOYEE":
        query = query.filter(Incident.created_by==user_id)
    elif user.role not in ["SUPPORT_ENGINEER","ADMIN"]:
        raise ForbiddenError("You are not authorized to view incidents")

    if status:
        status = status.upper()
        query = query.filter(Incident.status == status)

    if priority:
        priority = priority.upper()
        if priority not in ALLOWED_PRIORITIES:
            raise BadRequestError("Invalid priority")

        query = query.filter(Incident.priority == priority)

    query = query.order_by(Incident.created_by.desc(),Incident.id.desc())
    page = max(page,1)
    per_page = max(1,min(per_page,100))

    return query.paginate(
        page=page,
        per_page=per_page,
        error_out=False
    )

def assign_incident(incident_id,team_id,engineer_id,changed_by):
    incident = db.session.get(Incident,incident_id)
    if incident is None:
        raise NotFoundError("Incident not found")

    if incident.status != "OPEN":
        raise BadRequestError("Only OPEN incidents can be assigned")

    team = db.session.get(Team,team_id)
    if team is None:
        raise NotFoundError("Team not found")

    engineer = db.session.get(User,engineer_id)
    if engineer is None:
        raise NotFoundError("Engineer not found")

    if engineer.role != "SUPPORT_ENGINEER":
        raise BadRequestError("Selected user is not a support engineer")

    if engineer.team_id  != team.id:
        raise BadRequestError("Engineer does not belong to selected team")

    old_assigned_to = incident.assigned_to
    incident.assigned_team = team.id
    incident.assigned_to = engineer.id
    incident.status = "ASSIGNED"

    audit_log = AuditLog(
        incident_id=incident.id,
        action="ASSIGNMENT_CHANGED",
        old_value = str(old_assigned_to) if old_assigned_to else None,
        new_value=str(engineer.id),
        changed_by = changed_by
    )

    #notification = Notification(user_id=engineer.id,message=f"{incident.ticket_number} has been assigned to you")
    try:
        db.session.add(audit_log)
        #db.session.add(notification)
        db.session.commit()
        return incident

    except Exception:
        db.session.rollback()
        raise

def incident_update_status(incident_id,new_status,changed_by):
    incident = db.session.get(Incident,incident_id)
    if incident is None:
        raise NotFoundError("Incident not found")
    if not new_status:
        raise BadRequestError("status is required")

    new_status = new_status.upper()
    current_status = incident.status
    allowed_statuses = ALLOWED_STATUS_TRANSITIONS.get(current_status,[])

    if new_status not in allowed_statuses:
        raise BadRequestError(f"Cannot change status from {current_status} to {new_status}")

    incident.status = new_status
    if new_status == "RESOLVED":
        incident.resolved_at = datetime.now(timezone.utc)

    audit_log = AuditLog(
        incident_id=incident.id,
        action="STATUS_CHANGED",
        old_value=current_status,
        new_value=new_status,
        changed_by=changed_by
    )
    db.session.add(audit_log)

    # if new_status == "RESOLVED":
    #     creator = db.session.get(User,incident.created_by)
    #     notification = Notification(user_id=incident.created_by,message=f"{incident.ticket_number} has been resolved")
    #     db.session.add(notification)

    try:
        db.session.commit()
        return incident
    except Exception:
        db.session.rollback()
        raise
    # finally:
    #     if new_status == "RESOLVED" and creator:
    #         send_notification_email.delay(creator.email,f"{incident.ticket_number} has been resolved")

def create_incident_comment(incident_id,user_id,data):
    # Validate incident access
    incident = get_incident_by_id(incident_id,user_id)
    user = db.session.get(User, user_id)
    comment_type = data.get("comment_type","PUBLIC")
    # Employees cannot create internal comments
    if (user.role == "EMPLOYEE" and comment_type == "INTERNAL"):
        raise ForbiddenError("Employees cannot create internal comments")

    comment = Comment(
        incident_id=incident.id,
        user_id=user_id,
        message=data["message"].strip(),
        comment_type=comment_type
    )

    try:
        db.session.add(comment)
        db.session.commit()
        return comment

    except Exception:
        db.session.rollback()
        raise

def get_incident_comments(incident_id, user_id):
    # Validate incident access
    incident = get_incident_by_id(incident_id,user_id)
    user = db.session.get(User, user_id)
    query = Comment.query.filter_by(incident_id=incident.id)

    # Employees can see only public comments
    if user.role == "EMPLOYEE":
        query = query.filter(Comment.comment_type == "PUBLIC")
    comments = query.order_by(Comment.created_at.asc()).all()

    return comments

def get_incident_history(incident_id,user_id):
    # Validate incident access
    incident = get_incident_by_id(incident_id,user_id)
    history = AuditLog.query.filter_by(incident_id=incident.id).order_by(AuditLog.created_at.asc()).all()
    return history