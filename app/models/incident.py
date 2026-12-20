from app.extensions import db
from datetime import datetime,timezone

class Incident(db.Model):
    __tablename__ = "incidents"

    id              = db.Column(db.Integer,primary_key=True)
    ticket_number   = db.Column(db.String(20),unique=True,nullable=True)
    title           = db.Column(db.String(200),nullable=False)
    description     = db.Column(db.Text,nullable=False)
    priority        = db.Column(db.String(20),nullable=False,default="MEDIUM")
    status          = db.Column(db.String(30),nullable=False,default="OPEN")
    created_by      = db.Column(db.Integer,db.ForeignKey("users.id"),nullable=False)
    assigned_to     = db.Column(db.Integer,db.ForeignKey("users.id"),nullable=True)
    assigned_team   = db.Column(db.Integer,db.ForeignKey("teams.id"),nullable=True)
    created_at      = db.Column(db.DateTime(timezone=True),default=lambda: datetime.now(timezone.utc),nullable=False)
    updated_at      = db.Column(db.DateTime(timezone=True),default=lambda: datetime.now(timezone.utc),onupdate= lambda: datetime.now(timezone.utc),nullable=False)
    sla_due_at      = db.Column(db.DateTime(timezone=True),nullable=True)
    resolved_at     = db.Column(db.DateTime(timezone=True),nullable=True)
