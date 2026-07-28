import pytest
from unittest.mock import Mock
from recipe.domainmodel.recipe import Recipe
from recipe.domainmodel.author import Author
from recipe.domainmodel.category import Category
from recipe.domainmodel.nutrition import Nutrition
from datetime import datetime


class TestHomeRoutes:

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

    @pytest.fixture
    def client(self, app_context):
        return app_context.test_client()

    def test_home_route_returns_200(self, client):
        response = client.get('/')
        assert response.status_code == 200

    def test_home_route_renders_template(self, client):
        response = client.get('/')
        assert b'Discover Amazing Recipes' in response.data

    def test_home_route_includes_featured_recipes(self, client):
        response = client.get('/')
        assert b'Chocolate Cake' in response.data

    def test_home_route_includes_recipe_of_day(self, client):
        response = client.get('/')
        assert b'by Test Author' in response.data

    def test_home_route_includes_categories(self, client):
        response = client.get('/')
        assert b'Desserts' in response.data

    def test_home_route_includes_stats(self, client):
        response = client.get('/')
        assert b'Total Recipes' in response.data

    def test_home_route_with_no_recipes(self, app_context, client):
        app_context.repository.list_recipes.return_value = []
        app_context.repository.list_categories.return_value = []

        response = client.get('/')
        assert b'Total Recipes' in response.data
        assert b'0' in response.data

    def test_home_route_featured_recipes_limit(self, app_context, mock_repo):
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

    def test_home_route_stats_calculation(self, app_context, mock_repo):
        with app_context.app_context():
            from recipe.services.recipe_service import RecipeService
            service = RecipeService(mock_repo)
            result = service.get_home_data()
            stats = result["stats"]
            assert stats["total_recipes"] == 2
            assert stats["total_authors"] == 1
            assert stats["total_categories"] == 1

    def test_home_route_recipe_of_day_consistency(self, app_context, mock_repo):
        with app_context.app_context():
            from recipe.services.recipe_service import RecipeService
            service = RecipeService(mock_repo)
            result1 = service.get_home_data()
            result2 = service.get_home_data()
            assert result1["recipe_of_day"] == result2["recipe_of_day"]

    def test_home_route_categories_sorted_by_recipe_count(self, app_context, mock_repo):
        with app_context.app_context():
            from recipe.services.recipe_service import RecipeService
            service = RecipeService(mock_repo)
            result = service.get_home_data()
            categories = result["categories"]
            assert len(categories) == 1
            assert categories[0].name == "Desserts"


class TestBrowseRoutes:

    @pytest.fixture
    def mock_repo(self):
        repo = Mock()

        author1 = Author(1, "Test Author")
        recipe1 = Recipe(1, "Chocolate Cake", author1, cook_time=30, preparation_time=15)
        recipe2 = Recipe(2, "Apple Pie", author1, cook_time=60, preparation_time=30)

        repo.list_recipes.return_value = [recipe1, recipe2]

        return repo

    @pytest.fixture
    def app_context(self, mock_repo):
        from recipe import create_app

        app = create_app()
        app.repository = mock_repo
        return app

    @pytest.fixture
    def client(self, app_context):
        return app_context.test_client()

    def test_browse_route_returns_200(self, client):
        response = client.get('/browse/')
        assert response.status_code == 200

    def test_browse_route_renders_template(self, client):
        response = client.get('/browse/')
        assert b'Browse Recipes' in response.data


class TestCategoriesRoutes:

    @pytest.fixture
    def mock_repo(self):
        repo = Mock()

        category1 = Category("Desserts")
        category2 = Category("Main Course")

        repo.list_categories.return_value = [category1, category2]

        return repo

    @pytest.fixture
    def app_context(self, mock_repo):
        from recipe import create_app

        app = create_app()
        app.repository = mock_repo
        return app

    @pytest.fixture
    def client(self, app_context):
        return app_context.test_client()

    def test_categories_list_route_returns_200(self, client):
        response = client.get('/categories/')
        assert response.status_code == 200

    def test_categories_list_route_renders_template(self, client):
        response = client.get('/categories/')
        assert b'Categories' in response.data


class TestRecipesRoutes:

    @pytest.fixture
    def mock_repo(self):
        repo = Mock()

        author1 = Author(1, "Test Author")
        recipe1 = Recipe(1, "Chocolate Cake", author1, cook_time=30, preparation_time=15)

        repo.get_recipe.return_value = recipe1
        repo.get_recipe_reviews.return_value = []
        repo.get_next_review_id.return_value = 1

        return repo

    @pytest.fixture
    def app_context(self, mock_repo):
        from recipe import create_app

        app = create_app()
        app.repository = mock_repo
        return app

    @pytest.fixture
    def client(self, app_context):
        return app_context.test_client()

    def test_recipe_detail_route_returns_200(self, client):
        response = client.get('/recipes/1')
        assert response.status_code == 200

    def test_recipe_detail_route_renders_template(self, client):
        response = client.get('/recipes/1')
        assert b'Chocolate Cake' in response.data