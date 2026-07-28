from flask import Blueprint, render_template, request, current_app
from flask_login import current_user
from recipe.services.recipe_service import RecipeService
from recipe.services.favourite_service import FavouriteService

search_bp = Blueprint("search", __name__)


@search_bp.route("/")
def search():
    """Search page"""
    query = request.args.get('q', '').strip()
    category = request.args.get('category', '')
    author = request.args.get('author', '')
    sort_by = request.args.get('sort', 'name')

    service = RecipeService(current_app.repository)

    categories = service.get_all_categories()
    authors = service.get_all_authors()

    recipes = service.search_recipes(
        query=query,
        category=category,
        author=author,
        sort_by=sort_by
    )


    if current_user.is_authenticated:
        favourite_service = FavouriteService(current_app.repository)
        for recipe in recipes:
            recipe.is_favourited = favourite_service.is_favourited(current_user, recipe)
    else:
        for recipe in recipes:
            recipe.is_favourited = False

    return render_template(
        "search.html",
        recipes=recipes,
        query=query,
        selected_category=category,
        selected_author=author,
        sort_by=sort_by,
        categories=categories,
        authors=authors
    )