import pytest
from unittest.mock import Mock
from recipe.domainmodel.recipe import Recipe
from recipe.domainmodel.author import Author
from recipe.domainmodel.category import Category
from recipe.domainmodel.nutrition import Nutrition
from datetime import datetime


class TestHomeRoutesSimple:

    @pytest.fixture
    def mock_repo(self):
        repo = Mock()

        author1 = Author(1, "Test Author")
        category1 = Category("Desserts")
        nutrition1 = Nutrition(1, 300.0, 10.0, 5.0, 50.0, 200.0, 30.0, 5.0, 20.0, 8.0)

        recipe1 = Recipe(1, "Chocolate Cake", author1, cook_time=30, preparation_time=15,
                         description="Delicious chocolate cake", category=category1, nutrition=nutrition1)
        recipe2 = Recipe(2, "Apple Pie", author1, cook_time=60, preparation_time=30,
                         description="Classic apple pie", category=category1)

        category1.add_recipe(recipe1)
        category1.add_recipe(recipe2)

        repo.list_recipes.return_value = [recipe1, recipe2]
        repo.list_categories.return_value = [category1]

        return repo

    @pytest.fixture
    def app_context(self, mock_repo):
        from recipe import create_app

        app = create_app()
        app.repository = mock_repo
        return app

    def test_home_function_returns_template_variables(self, app_context, mock_repo):
        with app_context.app_context():
            from recipe.services.recipe_service import RecipeService
            service = RecipeService(mock_repo)
            result = service.get_home_data()

            assert "featured" in result
            assert "recipe_of_day" in result
            assert "categories" in result
            assert "stats" in result

            assert len(result["featured"]) <= 6
            assert result["stats"]["total_recipes"] == 2
            assert result["stats"]["total_authors"] == 1
            assert result["stats"]["total_categories"] == 1

    def test_home_featured_recipes_limit(self, app_context, mock_repo):
        recipes = []
        for i in range(1, 11):
            author = Author(i, f"Author {i}")
            recipe = Recipe(i, f"Recipe {i}", author)
            recipes.append(recipe)

        mock_repo.list_recipes.return_value = recipes

        with app_context.app_context():
            from recipe.services.recipe_service import RecipeService
            service = RecipeService(mock_repo)
            result = service.get_home_data()

            assert len(result["featured"]) == 6
            assert result["stats"]["total_recipes"] == 10

    def test_home_stats_calculation(self, app_context, mock_repo):
        with app_context.app_context():
            from recipe.services.recipe_service import RecipeService
            service = RecipeService(mock_repo)
            result = service.get_home_data()

            stats = result["stats"]
            assert stats["total_recipes"] == 2
            assert stats["total_authors"] == 1
            assert stats["total_categories"] == 1
            assert stats["avg_rating"] == 0.0

    def test_home_recipe_of_day_consistency(self, app_context, mock_repo):
        with app_context.app_context():
            from recipe.services.recipe_service import RecipeService
            service = RecipeService(mock_repo)

            result1 = service.get_home_data()
            result2 = service.get_home_data()

            assert result1["recipe_of_day"] == result2["recipe_of_day"]

    def test_home_categories_sorted_by_recipe_count(self, app_context, mock_repo):
        with app_context.app_context():
            from recipe.services.recipe_service import RecipeService
            service = RecipeService(mock_repo)
            result = service.get_home_data()

            categories = result["categories"]
            assert len(categories) == 1
            assert categories[0].name == "Desserts"
            assert len(categories[0].recipes) == 2

    def test_home_with_no_recipes(self, app_context, mock_repo):
        mock_repo.list_recipes.return_value = []
        mock_repo.list_categories.return_value = []

        with app_context.app_context():
            from recipe.services.recipe_service import RecipeService
            service = RecipeService(mock_repo)
            result = service.get_home_data()

            assert len(result["featured"]) == 0
            assert result["recipe_of_day"] is None
            assert len(result["categories"]) == 0
            assert result["stats"]["total_recipes"] == 0
            assert result["stats"]["total_authors"] == 0
            assert result["stats"]["total_categories"] == 0
            assert result["stats"]["avg_rating"] == 0.0

    def test_home_recipe_of_day_based_on_date(self, app_context, mock_repo):
        with app_context.app_context():
            from recipe.services.recipe_service import RecipeService
            service = RecipeService(mock_repo)
            result = service.get_home_data()

            assert result["recipe_of_day"] is not None
            assert result["recipe_of_day"] in mock_repo.list_recipes.return_value

    def test_home_featured_recipes_random_selection(self, app_context, mock_repo):
        with app_context.app_context():
            from recipe.services.recipe_service import RecipeService
            service = RecipeService(mock_repo)
            result = service.get_home_data()

            featured = result["featured"]
            assert len(featured) <= 6
            assert all(recipe in mock_repo.list_recipes.return_value for recipe in featured)