from app.extensions import db

class Team(db.Model):

    __tablename__ = "teams"

    id          = db.Column(db.Integer,primary_key=True)
    name        = db.Column(db.String(100),nullable=False,unique=True)
    description = db.Column(db.String(255),nullable=True)
    users       = db.relationship("User",backref="team")