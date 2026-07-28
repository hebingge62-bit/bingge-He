from flask import Blueprint, render_template, redirect, url_for, flash, request, current_app
from flask_login import login_required, current_user
from recipe.forms.review_forms import ReviewForm
from recipe.services.review_service import ReviewService
from recipe.services.recipe_service import RecipeService

review_bp = Blueprint("review", __name__)


@review_bp.route("/recipe/<int:recipe_id>/review", methods=["GET", "POST"])
@login_required
def add_review(recipe_id: int):
    """Add review page"""
    recipe_service = RecipeService(current_app.repository)
    recipe = recipe_service.get_recipe_by_id(recipe_id)

    if not recipe:
        flash('Recipe not found', 'error')
        return redirect(url_for('browse.browse'))

    review_service = ReviewService(current_app.repository)
    existing_review = review_service.get_user_review_for_recipe(current_user, recipe)

    if existing_review:
        flash('You have already reviewed this recipe', 'info')
        return redirect(url_for('recipes.detail', recipe_id=recipe_id))

    form = ReviewForm()
    if form.validate_on_submit():
        try:
            review_service.create_review(
                user=current_user,
                recipe=recipe,
                rating=form.rating.data,
                comment=form.comment.data
            )
            flash('Review submitted successfully!', 'success')
            return redirect(url_for('recipes.detail', recipe_id=recipe_id))
        except ValueError as e:
            flash(str(e), 'error')

    return render_template("review/add_review.html", form=form, recipe=recipe)


@review_bp.route("/review/<int:review_id>/edit", methods=["GET", "POST"])
@login_required
def edit_review(review_id: int):
    """Edit review page"""
    review_service = ReviewService(current_app.repository)
    review = review_service.get_review_by_id(review_id)

    if not review:
        flash('Review not found', 'error')
        return redirect(url_for('browse.browse'))

    if review.user != current_user:
        flash('You can only edit your own reviews', 'error')
        return redirect(url_for('recipes.detail', recipe_id=review.recipe.id))

    form = ReviewForm()
    if form.validate_on_submit():
        try:
            review_service.update_review(
                review=review,
                rating=form.rating.data,
                comment=form.comment.data
            )
            flash('Review updated successfully!', 'success')
            return redirect(url_for('recipes.detail', recipe_id=review.recipe.id))
        except ValueError as e:
            flash(str(e), 'error')
    else:
        form.rating.data = review.rating
        form.comment.data = review.comment

    return render_template("review/edit_review.html", form=form, review=review)


@review_bp.route("/review/<int:review_id>/delete", methods=["POST"])
@login_required
def delete_review(review_id: int):
    """Delete review"""
    review_service = ReviewService(current_app.repository)
    review = review_service.get_review_by_id(review_id)

    if not review:
        flash('Review not found', 'error')
        return redirect(url_for('browse.browse'))

    if review.user != current_user:
        flash('You can only delete your own reviews', 'error')
        return redirect(url_for('recipes.detail', recipe_id=review.recipe.id))

    try:
        review_service.delete_review(review)
        flash('Review deleted successfully!', 'success')
    except Exception as e:
        flash('Error deleting review', 'error')

    return redirect(url_for('recipes.detail', recipe_id=review.recipe.id))