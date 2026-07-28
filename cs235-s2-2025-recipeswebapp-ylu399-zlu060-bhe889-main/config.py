from os import environ
from dotenv import load_dotenv

# Load environment variables from file .env, stored in this directory.
load_dotenv()

class Config:
    """Set Flask configuration from .env file."""

    # Flask configuration
    FLASK_APP = environ.get('FLASK_APP', 'wsgi.py')
    FLASK_ENV = environ.get('FLASK_ENV', 'development')
    SECRET_KEY = environ.get('SECRET_KEY', '+Fus{=8MSV99y2ahF:@gcjtB_&J7f?}g')
    TESTING = environ.get('TESTING', 'False')
    REPOSITORY = environ.get('REPOSITORY', 'database')

    # Flask URL configuration

    APPLICATION_ROOT = '/'
    PREFERRED_URL_SCHEME = 'http'

    # Database configuration
    SQLALCHEMY_DATABASE_URI = environ.get('SQLALCHEMY_DATABASE_URI', 'sqlite:///instance/recipes.db')
    echo_string = environ.get('SQLALCHEMY_ECHO', 'False')
    SQLALCHEMY_ECHO = False
    if echo_string and echo_string.lower().strip() == "true":
        SQLALCHEMY_ECHO = True