from functools import wraps
from flask import jsonify
from flask_jwt_extended import get_jwt_identity
from app.extensions import db
from app.models.user import User


def roles_required(*allowed_roles):
    def decorator(function):
        @wraps(function)
        def wrapper(*args, **kwargs):
            user_id = get_jwt_identity()
            user = db.session.get(User, int(user_id))
            if user is None:
                return jsonify({"error":"User not found"}),404

            if user.role not in allowed_roles:
                return jsonify({"error":"You are not authorised to perform this action"}),403

            return function(*args, **kwargs)
        return wrapper
    return decorator