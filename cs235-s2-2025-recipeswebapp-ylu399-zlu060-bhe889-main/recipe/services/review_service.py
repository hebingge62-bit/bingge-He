from typing import List, Optional
from recipe.adapters.repository.abstract_repository import AbstractRepository
from recipe.domainmodel.review import Review
from recipe.domainmodel.user import User
from recipe.domainmodel.recipe import Recipe
from datetime import datetime

class ReviewService:
    def __init__(self, repository: AbstractRepository):
        self.repository = repository

    def create_review(self, user: User, recipe: Recipe, rating: float, comment: str) -> Review:
        """Create new review"""
        if not user or not recipe:
            raise ValueError("User and recipe are required")

        if rating < 0 or rating > 5:
            raise ValueError("Rating must be between 0 and 5")

        if not comment or len(comment.strip()) < 10:
            raise ValueError("Comment must be at least 10 characters long")

        existing_review = self.get_user_review_for_recipe(user, recipe)
        if existing_review:
            raise ValueError("You have already reviewed this recipe")

        review_id = self.repository.get_next_review_id()

        review = Review(review_id, user, recipe, rating, comment.strip())

        self.repository.add_review(review)

        recipe.add_review(review)

        return review

    def get_user_review_for_recipe(self, user: User, recipe: Recipe) -> Optional[Review]:
        """Get user review for specific recipe"""
        for review in user.reviews:
            if review.recipe == recipe:
                return review
        return None

    def get_recipe_reviews(self, recipe: Recipe, sort_by: str = "created_at") -> List[Review]:
        """Get all reviews for a recipe"""
        # 直接从数据库获取评论，而不是从recipe.reviews
        reviews = self.repository.get_recipe_reviews(recipe)

        if sort_by == "created_at":
            reviews.sort(key=lambda r: r.created_at, reverse=True)
        elif sort_by == "rating":
            reviews.sort(key=lambda r: r.rating, reverse=True)

        return reviews

    def update_review(self, review: Review, rating: float, comment: str) -> Review:
        """Update review"""
        if rating < 0 or rating > 5:
            raise ValueError("Rating must be between 0 and 5")

        if not comment or len(comment.strip()) < 10:
            raise ValueError("Comment must be at least 10 characters long")

        review._Review__rating = float(rating)
        review._Review__comment = comment.strip()

        review.recipe._Recipe__update_rating()

        return review

    def delete_review(self, review: Review) -> None:
        """Delete review"""
        review.recipe.remove_review(review)

        self.repository.remove_review(review)

    def get_review_by_id(self, review_id: int) -> Optional[Review]:
        """Get review by ID"""
        return self.repository.get_review(review_id)