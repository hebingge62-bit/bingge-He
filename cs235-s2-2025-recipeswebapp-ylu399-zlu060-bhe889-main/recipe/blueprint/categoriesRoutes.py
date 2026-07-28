from flask import Blueprint, current_app, render_template, abort
from recipe.services.recipe_service import RecipeService

categories_bp = Blueprint("categories", __name__)

@categories_bp.get("/")
def list_categories():
    service = RecipeService(current_app.repository)
    categories = service.get_all_categories()
    return render_template("categoriesList.html", categories=categories)

# Allow slashes in category names
@categories_bp.get("/<path:category_name>")
def category_detail(category_name: str):
    service = RecipeService(current_app.repository)
    category = service.get_category_by_name(category_name.strip())

    if not category:
        abort(404, description="Category not found")

    return render_template("categoryDetail.html", category=category)

