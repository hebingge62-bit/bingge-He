import pytest
from unittest.mock import Mock
from recipe.services.recipe_service import RecipeService
from recipe.domainmodel.recipe import Recipe
from recipe.domainmodel.author import Author
from recipe.domainmodel.category import Category
from recipe.domainmodel.nutrition import Nutrition
from datetime import datetime


class TestRecipeService:

    @pytest.fixture
    def mock_repository(self):
        repo = Mock()

        author1 = Author(1, "Alice")
        author2 = Author(2, "Bob")
        category1 = Category("Desserts")
        category2 = Category("Main Course")

        nutrition1 = Nutrition(1, 300.0, 10.0, 5.0, 50.0, 200.0, 30.0, 5.0, 20.0, 8.0)
        nutrition2 = Nutrition(2, 450.0, 15.0, 8.0, 60.0, 300.0, 40.0, 8.0, 25.0, 12.0)

        recipe1 = Recipe(1, "Apple Pie", author1, cook_time=60, preparation_time=30,
                         description="Delicious apple pie", category=category1, nutrition=nutrition1)
        recipe2 = Recipe(2, "Chicken Curry", author2, cook_time=45, preparation_time=20,
                         description="Spicy chicken curry", category=category2, nutrition=nutrition2)
        recipe3 = Recipe(3, "Chocolate Cake", author1, cook_time=30, preparation_time=15,
                         description="Rich chocolate cake", category=category1)

        category1.add_recipe(recipe1)
        category1.add_recipe(recipe3)
        category2.add_recipe(recipe2)

        repo.list_recipes.return_value = [recipe1, recipe2, recipe3]
        repo.list_categories.return_value = [category1, category2]
        repo.list_authors.return_value = [author1, author2]
        repo.get_recipe.side_effect = lambda id: next((r for r in [recipe1, recipe2, recipe3] if r.id == id), None)
        repo.get_category.side_effect = lambda name: next((c for c in [category1, category2] if c.name == name), None)
        repo.get_author.side_effect = lambda id: next((a for a in [author1, author2] if a.id == id), None)

        return repo

    @pytest.fixture
    def service(self, mock_repository):
        return RecipeService(mock_repository)

    def test_get_all_recipes(self, service, mock_repository):
        result = service.get_all_recipes(1, 2, "name", "asc")

        assert "items" in result
        assert "page" in result
        assert "pages" in result
        assert "total" in result
        assert len(result["items"]) == 2
        assert result["total"] == 3

    def test_get_recipe_by_id(self, service, mock_repository):
        recipe = service.get_recipe_by_id(1)

        assert recipe is not None
        assert recipe.id == 1
        assert recipe.name == "Apple Pie"

    def test_get_recipe_by_id_not_found(self, service, mock_repository):
        recipe = service.get_recipe_by_id(999)

        assert recipe is None

    def test_get_all_categories(self, service, mock_repository):
        categories = service.get_all_categories()

        assert len(categories) == 2
        assert any(c.name == "Desserts" for c in categories)
        assert any(c.name == "Main Course" for c in categories)

    def test_get_category_by_name(self, service, mock_repository):
        category = service.get_category_by_name("Desserts")

        assert category is not None
        assert category.name == "Desserts"
        assert len(category.recipes) == 2

    def test_get_category_by_name_not_found(self, service, mock_repository):
        category = service.get_category_by_name("NonExistent")

        assert category is None

    def test_get_all_authors(self, service, mock_repository):
        authors = service.get_all_authors()

        assert len(authors) == 2
        assert any(a.name == "Alice" for a in authors)
        assert any(a.name == "Bob" for a in authors)

    def test_get_author_by_id(self, service, mock_repository):
        author = service.get_author_by_id(1)

        assert author is not None
        assert author.id == 1
        assert author.name == "Alice"

    def test_get_author_by_id_not_found(self, service, mock_repository):
        author = service.get_author_by_id(999)

        assert author is None

    def test_get_home_data(self, service, mock_repository):
        data = service.get_home_data()

        assert "featured" in data
        assert "recipe_of_day" in data
        assert "categories" in data
        assert "stats" in data

        assert len(data["featured"]) <= 6
        assert data["stats"]["total_recipes"] == 3
        assert data["stats"]["total_authors"] == 2
        assert data["stats"]["total_categories"] == 2