from flask import jsonify, request
from app.extensions import db
from app.models.team import Team
from app.exceptions import BadRequestError, ConflictError, AppException,NotFoundError
from app.schemas.team_schema import TeamCreateSchema,TeamResponseSchema
from flask_smorest import Blueprint

teams_bp = Blueprint("teams",__name__)


@teams_bp.route("/create",methods=["POST"])
@teams_bp.arguments(TeamCreateSchema)
@teams_bp.response(201, TeamResponseSchema)
def create_team(data):
    name = data.get("name")
    existing_name = Team.query.filter_by(name=name).first()
    if existing_name:
        raise ConflictError("Team already exists")

    team = Team(name=name, description=data.get("description"))
    try:
        db.session.add(team)
        db.session.commit()
    except:
        db.session.rollback()
        raise AppException("Unable to create team")

    return team

@teams_bp.route("/get",methods=["GET"])
@teams_bp.response(200, TeamResponseSchema(many=True))
def get_team():
    teams = Team.query.all()
    return teams


@teams_bp.route("/get/<int:teamid>",methods=["GET"])
@teams_bp.response(200, TeamResponseSchema)
def get_team_byid(teamid):
    team = db.session.get(Team,teamid)
    return team
