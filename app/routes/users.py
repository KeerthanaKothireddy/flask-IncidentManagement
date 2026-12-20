from flask import jsonify, request
from flask_jwt_extended import jwt_required
from app.extensions import db
from app.models.user import User
from app.models.team import Team
from app.exceptions import NotFoundError, AppException, ConflictError
from app.schemas.user_schema import UserCreateSchema,UserResponseSchema
from werkzeug.security import generate_password_hash
from app.decorators import roles_required
from flask_smorest import Blueprint

users_bp = Blueprint("users",__name__)

@users_bp.route("/create",methods=["POST"])
@users_bp.arguments(UserCreateSchema)
@users_bp.response(201,UserResponseSchema)
def create_user(data):
    name = data.get("name")
    email = data.get("email")
    role = data.get("role")
    team_id = data.get("team_id")
    password = data.get("password")

    """Existing user check"""
    existing_user = User.query.filter_by(email= email).first()
    if existing_user:
        raise ConflictError("user with this email already exists")

    """ Team check """
    if team_id is not None:
        team = db.session.get(Team, team_id)
        if team is None:
            raise NotFoundError("Team not found")

    hashed_password = generate_password_hash(password)
    user = User(name=name,email=email,role=role,password_hash=hashed_password,team_id=team_id)
    try:
        db.session.add(user)
        db.session.commit()
    except Exception:
        db.session.rollback()
        raise AppException("Unable to create user")

    return user


@users_bp.route("/get",methods=["GET"])
@users_bp.doc(security=[{"BearerAuth": []}])
@users_bp.response(200, UserResponseSchema(many=True))
@jwt_required()
@roles_required("ADMIN")
def get_users():
    users = User.query.all()
    return users


@users_bp.route("/<int:user_id>",methods=["GET"])
@users_bp.doc(security=[{"BearerAuth": []}])
@users_bp.response(200, UserResponseSchema)
@jwt_required()
@roles_required("ADMIN")
def get_user(user_id):
    user = User.query.get_or_404(user_id)
    return user

