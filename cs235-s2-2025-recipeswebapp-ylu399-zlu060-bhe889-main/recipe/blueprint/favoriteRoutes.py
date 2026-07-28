from flask import Blueprint, render_template, redirect, url_for, flash, request, current_app
from flask_login import login_required, current_user
from recipe.services.recipe_service import RecipeService
from recipe.services.favourite_service import FavouriteService

favorite_bp = Blueprint("favorite", __name__)


@favorite_bp.route("/")
@login_required
def favorites():
    """Favorites page"""
    favourite_service = FavouriteService(current_app.repository)
    favourites = favourite_service.get_user_favourites(current_user)

    # 提取食谱列表
    recipes = [f.recipe for f in favourites]

    page = request.args.get('page', 1, type=int)
    per_page = 12

    start = (page - 1) * per_page
    end = start + per_page
    paginated_recipes = recipes[start:end]

    total_pages = (len(recipes) + per_page - 1) // per_page

    return render_template(
        "favorites.html",
        favorites=paginated_recipes,
        page=page,
        total_pages=total_pages,
        has_prev=page > 1,
        has_next=page < total_pages,
        prev_page=page - 1 if page > 1 else None,
        next_page=page + 1 if page < total_pages else None
    )


@favorite_bp.route("/add/<int:recipe_id>", methods=["POST"])
@login_required
def add_favorite(recipe_id: int):
    """Add favorite"""
    recipe_service = RecipeService(current_app.repository)
    favourite_service = FavouriteService(current_app.repository)

    recipe = recipe_service.get_recipe_by_id(recipe_id)

    if not recipe:
        flash('Recipe not found', 'error')
        return redirect(url_for('browse.browse'))

    try:
        favourite_service.add_favourite(current_user, recipe)
        flash('Recipe added to favorites!', 'success')
    except ValueError as e:
        flash(str(e), 'info')

    next_page = request.args.get('next') or request.referrer or url_for('browse.browse')
    return redirect(next_page)


@favorite_bp.route("/remove/<int:recipe_id>", methods=["POST"])
@login_required
def remove_favorite(recipe_id: int):
    """Remove favorite"""
    recipe_service = RecipeService(current_app.repository)
    favourite_service = FavouriteService(current_app.repository)

    recipe = recipe_service.get_recipe_by_id(recipe_id)

    if not recipe:
        flash('Recipe not found', 'error')
        return redirect(url_for('browse.browse'))

    try:
        favourite_service.remove_favourite(current_user, recipe)
        flash('Recipe removed from favorites', 'success')
    except ValueError as e:
        flash(str(e), 'info')

    next_page = request.args.get('next') or request.referrer or url_for('browse.browse')
    return redirect(next_page)