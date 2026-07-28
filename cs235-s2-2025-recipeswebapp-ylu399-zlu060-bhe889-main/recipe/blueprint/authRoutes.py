from flask import Blueprint, render_template, redirect, url_for, flash, request, current_app
from flask_login import login_user, logout_user, login_required, current_user
from recipe.forms.auth_forms import LoginForm, RegistrationForm
from recipe.domainmodel.user import User
from recipe.services.user_service import UserService

auth_bp = Blueprint("auth", __name__)


@auth_bp.route("/login", methods=["GET", "POST"])
def login():
    """Login page"""
    if current_user.is_authenticated:
        return redirect(url_for('home.home'))

    form = LoginForm()
    if form.validate_on_submit():
        service = UserService(current_app.repository)
        user = service.authenticate_user(form.username.data, form.password.data)

        if user:
            login_user(user)
            next_page = request.args.get('next')
            if not next_page or not next_page.startswith('/'):
                next_page = url_for('home.home')
            flash('Login successful!', 'success')
            return redirect(next_page)
        else:
            flash('Invalid username or password', 'error')

    return render_template("auth/login.html", form=form)


@auth_bp.route("/register", methods=["GET", "POST"])
def register():
    """Registration page"""
    if current_user.is_authenticated:
        return redirect(url_for('home.home'))

    form = RegistrationForm()
    if form.validate_on_submit():
        service = UserService(current_app.repository)
        try:
            user = service.create_user(
                username=form.username.data,
                email=form.email.data,
                password=form.password.data
            )
            login_user(user)
            flash('Registration successful! Welcome!', 'success')
            return redirect(url_for('home.home'))
        except ValueError as e:
            flash(str(e), 'error')

    return render_template("auth/register.html", form=form)


@auth_bp.route("/logout")
@login_required
def logout():
    """Logout"""
    logout_user()
    flash('You have been logged out', 'info')
    return redirect(url_for('home.home'))
