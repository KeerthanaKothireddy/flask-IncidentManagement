from flask import Flask,jsonify
from .extensions import db, migrate, jwt
from .config import Config
from . import models
from flask_smorest import Api
from app.exceptions import AppException
def create_app(config_class=None):
    app = Flask(__name__)

    if config_class:
        app.config.from_object(config_class)
    else:
        app.config.from_object("app.config.Config")

    db.init_app(app)
    migrate.init_app(app, db)
    jwt.init_app(app)
    api = Api(app)
    api.spec.components.security_scheme(
    "BearerAuth",
    {
        "type": "http",
        "scheme": "bearer",
        "bearerFormat": "JWT"
    }
)
    @app.errorhandler(AppException)
    def handle_app_exception(error):

        return jsonify({
            "error": error.message
        }), error.status_code
    from app.routes.incidents import incident_bp
    from app.routes.teams import teams_bp
    from app.routes.users import users_bp
    from app.routes.auth import auth_bp

    api.register_blueprint(teams_bp, url_prefix="/api/teams")
    api.register_blueprint(incident_bp,url_prefix="/api/incidents")
    api.register_blueprint(users_bp,url_prefix="/api/users")
    api.register_blueprint(auth_bp,url_prefix="/api/auth")

    for rule in app.url_map.iter_rules():
        print(rule.endpoint, rule.rule)


    return app