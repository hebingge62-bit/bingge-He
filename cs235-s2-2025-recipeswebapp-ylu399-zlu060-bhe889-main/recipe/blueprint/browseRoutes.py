from flask import Blueprint, current_app, request, render_template
from flask_login import current_user
from recipe.services.recipe_service import RecipeService
from recipe.services.favourite_service import FavouriteService

browse_bp = Blueprint("browse", __name__)


@browse_bp.get("/")
def browse():
    per_page = current_app.config.get("PER_PAGE", 12)

    page = request.args.get('page', 1, type=int)
    if page < 1:
        page = 1

    sort_by = request.args.get('sort_by', 'name')
    sort_order = request.args.get('sort_order', 'asc')

    if sort_by not in ['name', 'author', 'cook_time', 'preparation_time', 'created_date']:
        sort_by = 'name'

    if sort_order not in ['asc', 'desc']:
        sort_order = 'asc'

    service = RecipeService(current_app.repository)
    data = service.get_all_recipes(page, per_page, sort_by, sort_order)


    if current_user.is_authenticated:
        favourite_service = FavouriteService(current_app.repository)
        for recipe in data['items']:
            recipe.is_favourited = favourite_service.is_favourited(current_user, recipe)
    else:
        for recipe in data['items']:
            recipe.is_favourited = False

    data['sort_by'] = sort_by
    data['sort_order'] = sort_order

    return render_template("recipesList.html", **data)