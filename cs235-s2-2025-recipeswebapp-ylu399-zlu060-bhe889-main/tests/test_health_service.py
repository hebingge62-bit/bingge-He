import pytest
from recipe.domainmodel.nutrition import Nutrition
from recipe.services.health_service import HealthService


class TestHealthService:

    def test_calculate_health_stars_healthy_recipe(self):
        """Test health star calculation for healthy recipe"""
        # Create healthy nutrition data
        nutrition = Nutrition(
            nutrition_id=1,
            calories=200.0,  # Low calories
            fat=5.0,  # Low fat
            sodium=100.0,  # Low sodium
            sugar=10.0,  # Low sugar
            fiber=15.0,  # High fiber
            protein=20.0  # High protein
        )

        health_stars = nutrition.calculate_health_stars()

        # Should get high star rating
        assert health_stars >= 4.0

    def test_calculate_health_stars_unhealthy_recipe(self):
        """Test health star calculation for unhealthy recipe"""
        # Create unhealthy nutrition data
        nutrition = Nutrition(
            nutrition_id=1,
            calories=800.0,  # High calories
            fat=50.0,  # High fat
            sodium=2000.0,  # High sodium
            sugar=80.0,  # High sugar
            fiber=2.0,  # Low fiber
            protein=5.0  # Low protein
        )

        health_stars = nutrition.calculate_health_stars()

        # Should get low star rating
        assert health_stars <= 2.0

    def test_calculate_health_stars_moderate_recipe(self):
        """Test health star calculation for moderate recipe"""
        # Create moderate nutrition data
        nutrition = Nutrition(
            nutrition_id=1,
            calories=300.0,  # Lower calories
            fat=10.0,  # Lower fat
            sodium=300.0,  # Lower sodium
            sugar=15.0,  # Lower sugar
            fiber=6.0,  # Moderate fiber
            protein=15.0  # Moderate protein
        )

        health_stars = nutrition.calculate_health_stars()

        # Should get moderate star rating
        assert 2.0 <= health_stars <= 4.0

    def test_get_health_rating_text_excellent(self):
        """Test excellent health rating text"""
        nutrition = Nutrition(
            nutrition_id=1,
            calories=150.0,
            fat=3.0,
            sodium=50.0,
            sugar=5.0,
            fiber=20.0,
            protein=25.0
        )

        rating_text = nutrition.get_health_rating_text()
        assert rating_text == "Excellent"

    def test_get_health_rating_text_poor(self):
        """Test poor health rating text"""
        nutrition = Nutrition(
            nutrition_id=1,
            calories=1000.0,
            fat=80.0,
            sodium=3000.0,
            sugar=100.0,
            fiber=1.0,
            protein=2.0
        )

        rating_text = nutrition.get_health_rating_text()
        assert rating_text == "Poor"

    def test_get_health_rating_color_green(self):
        """Test green health rating color"""
        nutrition = Nutrition(
            nutrition_id=1,
            calories=200.0,
            fat=5.0,
            sodium=100.0,
            sugar=10.0,
            fiber=15.0,
            protein=20.0
        )

        color = nutrition.get_health_rating_color()
        assert color == "#28a745"  # Green

    def test_get_health_rating_color_red(self):
        """Test red health rating color"""
        nutrition = Nutrition(
            nutrition_id=1,
            calories=1000.0,
            fat=80.0,
            sodium=3000.0,
            sugar=100.0,
            fiber=1.0,
            protein=2.0
        )

        color = nutrition.get_health_rating_color()
        assert color == "#dc3545"  # Red

    def test_health_stars_boundary_conditions(self):
        """Test boundary conditions"""
        # Test minimum score (0 points)
        nutrition = Nutrition(
            nutrition_id=1,
            calories=0.0,
            fat=0.0,
            sodium=0.0,
            sugar=0.0,
            fiber=0.0,
            protein=0.0
        )

        health_stars = nutrition.calculate_health_stars()
        assert health_stars == 5.0  # Base score 100 points, converted to 5 stars

        # Test maximum score scenario
        nutrition = Nutrition(
            nutrition_id=1,
            calories=2000.0,
            fat=100.0,
            sodium=5000.0,
            sugar=200.0,
            fiber=0.0,
            protein=0.0
        )

        health_stars = nutrition.calculate_health_stars()
        assert health_stars == 0.0  # Should be minimum star rating