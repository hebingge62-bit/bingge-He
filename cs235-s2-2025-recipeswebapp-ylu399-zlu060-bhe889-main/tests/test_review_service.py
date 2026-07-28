import pytest
from unittest.mock import Mock
from recipe.services.review_service import ReviewService
from recipe.domainmodel.user import User
from recipe.domainmodel.recipe import Recipe
from recipe.domainmodel.author import Author
from recipe.domainmodel.review import Review
from datetime import datetime


class TestReviewService:

    @pytest.fixture
    def mock_repository(self):
        repo = Mock()
        repo.get_next_review_id.return_value = 1
        repo.get_recipe_reviews.return_value = []
        return repo

    @pytest.fixture
    def review_service(self, mock_repository):
        return ReviewService(mock_repository)

    @pytest.fixture
    def sample_user(self):
        return User(1, "testuser", "test@example.com")

    @pytest.fixture
    def sample_author(self):
        return Author(1, "Test Author")

    @pytest.fixture
    def sample_recipe(self, sample_author):
        return Recipe(1, "Test Recipe", sample_author)

    def test_create_review_success(self, review_service, mock_repository, sample_user, sample_recipe):
        """Test successful review creation"""
        review = review_service.create_review(
            user=sample_user,
            recipe=sample_recipe,
            rating=4.5,
            comment="This is a great recipe!"
        )

        assert isinstance(review, Review)
        assert review.user == sample_user
        assert review.recipe == sample_recipe
        assert review.rating == 4.5
        assert review.comment == "This is a great recipe!"
        mock_repository.add_review.assert_called_once_with(review)

    def test_create_review_invalid_rating(self, review_service, sample_user, sample_recipe):
        """Test exception when invalid rating"""
        with pytest.raises(ValueError, match="Rating must be between 0 and 5"):
            review_service.create_review(
                user=sample_user,
                recipe=sample_recipe,
                rating=6.0,
                comment="This is a great recipe!"
            )

    def test_create_review_short_comment(self, review_service, sample_user, sample_recipe):
        """Test exception when comment too short"""
        with pytest.raises(ValueError, match="Comment must be at least 10 characters long"):
            review_service.create_review(
                user=sample_user,
                recipe=sample_recipe,
                rating=4.5,
                comment="Short"
            )

    def test_create_review_duplicate(self, review_service, mock_repository, sample_user, sample_recipe):
        """Test exception when duplicate review"""
        # Simulate user already reviewed this recipe
        existing_review = Review(1, sample_user, sample_recipe, 4.0, "Previous comment")
        sample_user.add_review(existing_review)

        with pytest.raises(ValueError, match="You have already reviewed this recipe"):
            review_service.create_review(
                user=sample_user,
                recipe=sample_recipe,
                rating=4.5,
                comment="This is a great recipe!"
            )

    def test_get_user_review_for_recipe(self, review_service, sample_user, sample_recipe):
        """Test getting user review for specific recipe"""
        # User has not reviewed this recipe
        review = review_service.get_user_review_for_recipe(sample_user, sample_recipe)
        assert review is None

        # User has reviewed this recipe
        existing_review = Review(1, sample_user, sample_recipe, 4.0, "Previous comment")
        sample_user.add_review(existing_review)

        review = review_service.get_user_review_for_recipe(sample_user, sample_recipe)
        assert review == existing_review

    def test_get_recipe_reviews(self, review_service, mock_repository, sample_user, sample_recipe):
        """Test getting all reviews for recipe"""
        # Add some reviews
        review1 = Review(1, sample_user, sample_recipe, 4.0, "Great recipe!")
        review2 = Review(2, sample_user, sample_recipe, 5.0, "Excellent recipe!")
        sample_recipe.add_review(review1)
        sample_recipe.add_review(review2)
        mock_repository.get_recipe_reviews.return_value = [review1, review2]

        reviews = review_service.get_recipe_reviews(sample_recipe, sort_by="rating")
        assert len(reviews) == 2
        # Sorted by rating, 5.0 should be first
        assert reviews[0].rating == 5.0
        assert reviews[1].rating == 4.0

    def test_update_review_success(self, review_service, sample_user, sample_recipe):
        """Test successful review update"""
        review = Review(1, sample_user, sample_recipe, 4.0, "Original comment")

        updated_review = review_service.update_review(
            review=review,
            rating=5.0,
            comment="Updated comment with more details"
        )

        assert updated_review.rating == 5.0
        assert updated_review.comment == "Updated comment with more details"

    def test_update_review_invalid_rating(self, review_service, sample_user, sample_recipe):
        """Test invalid rating when updating review"""
        review = Review(1, sample_user, sample_recipe, 4.0, "Original comment")

        with pytest.raises(ValueError, match="Rating must be between 0 and 5"):
            review_service.update_review(
                review=review,
                rating=6.0,
                comment="Updated comment"
            )

    def test_update_review_short_comment(self, review_service, sample_user, sample_recipe):
        """Test comment too short when updating review"""
        review = Review(1, sample_user, sample_recipe, 4.0, "Original comment")

        with pytest.raises(ValueError, match="Comment must be at least 10 characters long"):
            review_service.update_review(
                review=review,
                rating=5.0,
                comment="Short"
            )

    def test_delete_review(self, review_service, mock_repository, sample_user, sample_recipe):
        """Test deleting review"""
        review = Review(1, sample_user, sample_recipe, 4.0, "Comment to delete")
        sample_recipe.add_review(review)

        review_service.delete_review(review)

        mock_repository.remove_review.assert_called_once_with(review)
        assert review not in sample_recipe.reviews

    def test_get_review_by_id(self, review_service, mock_repository, sample_user, sample_recipe):
        """Test getting review by ID"""
        review = Review(1, sample_user, sample_recipe, 4.0, "Test comment")
        mock_repository.get_review.return_value = review

        result = review_service.get_review_by_id(1)
        assert result == review
        mock_repository.get_review.assert_called_once_with(1)