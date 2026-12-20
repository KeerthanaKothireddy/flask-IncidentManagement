from app.extensions import db
from datetime import timezone,datetime

class AuditLog(db.Model):
    __tablename__ = "auditlogs"

    id          = db.Column(db.Integer,primary_key=True)
    incident_id = db.Column(db.Integer,db.ForeignKey("incidents.id"),nullable=False)
    action      = db.Column(db.String(50),nullable=False)
    old_value   = db.Column(db.String(255),nullable=True)
    new_value   = db.Column(db.String(255),nullable=True)
    changed_by  = db.Column(db.Integer,db.ForeignKey("users.id"),nullable=False)
    created_at  = db.Column(db.DateTime(timezone=True),default=lambda:datetime.now(timezone.utc),nullable=False)
