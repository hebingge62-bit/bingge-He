from flask_wtf import FlaskForm
from wtforms import StringField, PasswordField, SubmitField, BooleanField
from wtforms.validators import DataRequired, Length, Email, EqualTo, ValidationError
from recipe.adapters.repository.abstract_repository import AbstractRepository

class LoginForm(FlaskForm):
    username = StringField('Username', validators=[DataRequired(), Length(min=3, max=20)])
    password = PasswordField('Password', validators=[DataRequired()])
    # “Remember Me” removed for persistent login — now all logins use session-level login only.
    submit = SubmitField('Login')

class RegistrationForm(FlaskForm):
    username = StringField('Username', validators=[DataRequired(), Length(min=3, max=20)])
    email = StringField('Email', validators=[DataRequired(), Email()])
    password = PasswordField('Password', validators=[DataRequired(), Length(min=6)])
    confirm_password = PasswordField('Confirm Password',
                                     validators=[DataRequired(), EqualTo('password', message='Passwords must match')])
    submit = SubmitField('Register')

    def validate_username(self, username):
        # Need to get repository from application context
        from flask import current_app
        if hasattr(current_app, 'repository'):
            existing_user = current_app.repository.get_user_by_username(username.data)
            if existing_user:
                raise ValidationError('Username already exists. Please choose a different one.')

    def validate_email(self, email):
        from flask import current_app
        if hasattr(current_app, 'repository'):
            existing_user = current_app.repository.get_user_by_email(email.data)
            if existing_user:
                raise ValidationError('Email already registered. Please use a different email.')