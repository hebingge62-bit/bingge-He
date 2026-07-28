from flask import Blueprint, current_app, render_template, abort, request, url_for
from flask_login import current_user
from werkzeug.exceptions import HTTPException
from recipe.services.recipe_service import RecipeService
from recipe.services.favourite_service import FavouriteService

recipes_bp = Blueprint("recipes", __name__)


@recipes_bp.get("/<int:recipe_id>")
def detail(recipe_id: int):
    try:
        service = RecipeService(current_app.repository)
        recipe = service.get_recipe_by_id(recipe_id)

        if not recipe:
            abort(404, description="Recipe not found")

        # 检查用户是否已收藏此食谱
        is_favourited = False
        if current_user.is_authenticated:
            favourite_service = FavouriteService(current_app.repository)
            is_favourited = favourite_service.is_favourited(current_user, recipe)

        # 加载评论数据
        from recipe.services.review_service import ReviewService
        review_service = ReviewService(current_app.repository)
        reviews = review_service.get_recipe_reviews(recipe)

        back_url = request.args.get('back_url')
        if not back_url:
            referer = request.headers.get('Referer')
            if referer and referer.startswith(request.host_url):
                back_url = referer
            else:
                back_url = url_for('browse.browse')

        return render_template(
            "recipesDetail.html",
            recipe=recipe,
            reviews=reviews,
            back_url=back_url,
            is_favourited=is_favourited
        )

    except ValueError:
        abort(400, description="Invalid recipe ID")
    except HTTPException:
        # Re-raise HTTP exceptions (like abort(404)) without modification
        raise
    except Exception as e:
        current_app.logger.error(f"Error loading recipe {recipe_id}: {e}")
        abort(500, description="Internal server error")