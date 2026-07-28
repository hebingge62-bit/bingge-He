from typing import Optional
from recipe.domainmodel.recipe import Recipe
from recipe.domainmodel.nutrition import Nutrition


class HealthService:
    """Health star rating calculation service"""

    @staticmethod
    def calculate_health_stars(recipe: Recipe) -> Optional[float]:
        """
        Calculate recipe health star rating (0-5 stars)

        Calculation formula:
        1. Base score: 100 points
        2. Deduct unhealthy factors:
           - High calories: 2 points per 100 calories
           - High fat: 1 point per 1g fat
           - High sodium: 1 point per 10mg sodium
           - High sugar: 2 points per 1g sugar
        3. Reward healthy factors:
           - High fiber: 2 points per 1g fiber
           - High protein: 1 point per 1g protein
        4. Convert final score to stars: score/20 = stars (max 5 stars)
        """
        if not recipe.nutrition:
            return None

        nutrition = recipe.nutrition
        base_score = 100.0

        # Deduct unhealthy factors
        calorie_penalty = (nutrition.calories / 100) * 2
        fat_penalty = nutrition.fat * 1
        sodium_penalty = (nutrition.sodium / 10) * 1
        sugar_penalty = nutrition.sugar * 2

        # Reward healthy factors
        fiber_bonus = nutrition.fiber * 2
        protein_bonus = nutrition.protein * 1

        # Calculate final score
        final_score = base_score - calorie_penalty - fat_penalty - sodium_penalty - sugar_penalty + fiber_bonus + protein_bonus

        # Ensure score is not negative
        final_score = max(0, final_score)

        # Convert to star rating (0-5 stars)
        health_stars = min(5.0, final_score / 20)

        return round(health_stars, 1)

    @staticmethod
    def get_health_rating_text(health_stars: Optional[float]) -> str:
        """Get health rating text description"""
        if health_stars is None:
            return "Health star rating unavailable"

        if health_stars >= 4.5:
            return "Excellent"
        elif health_stars >= 3.5:
            return "Very Good"
        elif health_stars >= 2.5:
            return "Good"
        elif health_stars >= 1.5:
            return "Fair"
        else:
            return "Poor"

    @staticmethod
    def get_health_rating_color(health_stars: Optional[float]) -> str:
        """Get health rating color"""
        if health_stars is None:
            return "#6c757d"  # Gray

        if health_stars >= 4.0:
            return "#28a745"  # Green
        elif health_stars >= 3.0:
            return "#ffc107"  # Yellow
        elif health_stars >= 2.0:
            return "#fd7e14"  # Orange
        else:
            return "#dc3545"  # Red