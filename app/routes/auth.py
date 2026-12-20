from flask_smorest import Blueprint
from flask_jwt_extended import (
    create_access_token,
    jwt_required,
    get_jwt_identity
)
from werkzeug.security import check_password_hash

from app.extensions import db
from app.models.user import User

from app.schemas.auth_schema import (
    LoginRequestSchema,
    TokenResponseSchema,
    UserResponseSchema
)


auth_bp = Blueprint("auth", __name__,description="Authentication APIs")

@auth_bp.route("/login", methods=["POST"])
@auth_bp.arguments(LoginRequestSchema)
@auth_bp.response(200, TokenResponseSchema)
def login(login_data):
    """Authenticate user and return access token."""
    user = db.session.scalar(db.select(User).where(User.email == login_data["email"]))
    if user is None:
        return {
            "error": "Invalid email or password"
        }, 401

    password_valid = check_password_hash(user.password_hash,login_data["password"])

    if not password_valid:
        return {
            "error": "Invalid email or password"
        }, 401

    access_token = create_access_token(identity=str(user.id))
    return {
        "access_token": access_token,
        "token_type": "bearer"
    }


@auth_bp.route("/me", methods=["GET"])
@auth_bp.response(200, UserResponseSchema)
@jwt_required()
def get_me():
    user_id = int(get_jwt_identity())
    user = db.session.get(User, user_id)
    if user is None:
        return {
            "error": "User not found"
        }, 404

    return user