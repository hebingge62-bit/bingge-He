class Nutrition:
    def __init__(self, nutrition_id: int, calories: float = 0.0, fat: float = 0.0,
                 saturated_fat: float = 0.0, cholesterol: float = 0.0, sodium: float = 0.0,
                 carbohydrates: float = 0.0, fiber: float = 0.0, sugar: float = 0.0,
                 protein: float = 0.0):
        self.__id = nutrition_id
        self.__calories = calories
        self.__fat = fat
        self.__saturated_fat = saturated_fat
        self.__cholesterol = cholesterol
        self.__sodium = sodium
        self.__carbohydrates = carbohydrates
        self.__fiber = fiber
        self.__sugar = sugar
        self.__protein = protein

    def __repr__(self) -> str:
        return f"<Nutrition {self.id}: {self.calories} kcal>"

    def __eq__(self, other) -> bool:
        if not isinstance(other, Nutrition):
            return False
        return self.id == other.id

    def __lt__(self, other) -> bool:
        if not isinstance(other, Nutrition):
            raise TypeError("Comparison must be between Nutrition instances")
        return self.calories < other.calories

    def __hash__(self) -> int:
        return hash(self.id)

    @property
    def id(self) -> int:
        return self.__id

    @property
    def calories(self) -> float:
        return self.__calories

    @property
    def fat(self) -> float:
        return self.__fat

    @property
    def saturated_fat(self) -> float:
        return self.__saturated_fat

    @property
    def cholesterol(self) -> float:
        return self.__cholesterol

    @property
    def sodium(self) -> float:
        return self.__sodium

    @property
    def carbohydrates(self) -> float:
        return self.__carbohydrates

    @property
    def fiber(self) -> float:
        return self.__fiber

    @property
    def sugar(self) -> float:
        return self.__sugar

    @property
    def protein(self) -> float:
        return self.__protein

    def calculate_health_stars(self) -> float:
        """
        Calculate health stars (0-5 stars)

        Formula:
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
        base_score = 100.0

        calorie_penalty = (self.__calories / 100) * 2
        fat_penalty = self.__fat * 1
        sodium_penalty = (self.__sodium / 10) * 1
        sugar_penalty = self.__sugar * 2

        fiber_bonus = self.__fiber * 2
        protein_bonus = self.__protein * 1

        final_score = base_score - calorie_penalty - fat_penalty - sodium_penalty - sugar_penalty + fiber_bonus + protein_bonus

        final_score = max(0, final_score)

        health_stars = min(5.0, final_score / 20)

        return round(health_stars, 1)

    def get_health_rating_text(self) -> str:
        """Get health rating text description"""
        health_stars = self.calculate_health_stars()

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

    def get_health_rating_color(self) -> str:
        """Get health rating color"""
        health_stars = self.calculate_health_stars()

        if health_stars >= 4.0:
            return "#28a745"  # Green
        elif health_stars >= 3.0:
            return "#ffc107"  # Yellow
        elif health_stars >= 2.0:
            return "#fd7e14"  # Orange
        else:
            return "#dc3545"  # Red