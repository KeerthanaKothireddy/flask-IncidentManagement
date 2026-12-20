from app.extensions import db

class User(db.Model):
    __tablename__ = "users"
    id              = db.Column(db.Integer,primary_key=True)
    name            = db.Column(db.String(100),nullable=False)
    email           = db.Column(db.String(120),nullable=False,unique=True)
    password_hash   = db.Column(db.String(255),nullable=False)
    role            = db.Column(db.String(50),nullable=False)
    team_id         = db.Column(db.Integer,db.ForeignKey("teams.id"),nullable=True)