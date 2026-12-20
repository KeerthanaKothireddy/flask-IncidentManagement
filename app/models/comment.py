from datetime import datetime, timezone
from app.extensions import db

class Comment(db.Model):
    __tablename__ = "comments"

    id           = db.Column(db.Integer,primary_key=True)
    incident_id  = db.Column(db.Integer,db.ForeignKey("incidents.id"),nullable=False)
    user_id      = db.Column(db.Integer,db.ForeignKey("users.id"),nullable=False)
    message      = db.Column(db.Text,nullable=False)
    comment_type = db.Column(db.String(20),nullable=False,default="PUBLIC")
    created_at   = db.Column(db.DateTime(timezone=True),default=lambda: datetime.now(timezone.utc),nullable=False)