
from flask import Blueprint, current_app, render_template
from recipe.services.recipe_service import RecipeService

home_bp = Blueprint("home", __name__)

@home_bp.get("/")
def home():
    service = RecipeService(current_app.repository)
    data = service.get_home_data()
    return render_template(
        "home.html",
        featured=data['featured'],
        recipe_of_day=data['recipe_of_day'],
        categories=data['categories'],
        stats=data['stats']
    )