import os

class Config:
    SQLALCHEMY_DATABASE_URI = os.getenv("DATABASE_URL","postgresql+psycopg2://postgres:Admin@localhost:5432/IncidentManagement_Flask")
    JWT_SECRET_KEY = os.getenv("JWT_SECRET_KEY","dev-secret")
    
    # Flask-Smorest configuration
    API_TITLE = "Incident Management API"
    API_VERSION = "v1"
    OPENAPI_VERSION = "3.0.3"

    # OpenAPI documentation configuration
    OPENAPI_URL_PREFIX = "/"
    OPENAPI_SWAGGER_UI_PATH = "/swagger"
    OPENAPI_SWAGGER_UI_URL = ("https://cdn.jsdelivr.net/npm/swagger-ui-dist/")