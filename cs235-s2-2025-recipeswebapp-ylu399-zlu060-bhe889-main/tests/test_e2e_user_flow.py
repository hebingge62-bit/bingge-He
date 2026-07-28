import pytest
from unittest.mock import Mock
from recipe import create_app
from recipe.domainmodel.recipe import Recipe
from recipe.domainmodel.author import Author
from recipe.domainmodel.category import Category
from recipe.domainmodel.nutrition import Nutrition
from recipe.adapters.datareader.csvdatareader import CSVDataReader


class TestE2EUserFlow:
    """End-to-end tests: Simulate complete user workflow"""

    @pytest.fixture
    def app(self):
        """Create test application"""
        app = create_app()
        app.config['TESTING'] = True
        app.config['WTF_CSRF_ENABLED'] = False
        return app

    @pytest.fixture
    def app_with_data(self, app, sample_data):
        """Create test application with sample data"""
        # Add sample data to repository
        app.repository.add_author(sample_data['author'])
        app.repository.add_category(sample_data['category'])
        app.repository.add_recipe(sample_data['recipe'])
        return app

    @pytest.fixture
    def client(self, app):
        """Create test client"""
        return app.test_client()

    @pytest.fixture
    def sample_data(self):
        """Create test data"""
        author = Author(1, "Test Chef")
        category = Category("Desserts")
        nutrition = Nutrition(1, calories=300.0, fat=10.0, protein=5.0, fiber=3.0, sugar=25.0)

        recipe = Recipe(
            recipe_id=1,
            name="Chocolate Cake",
            author=author,
            cook_time=30,
            preparation_time=15,
            description="A delicious chocolate cake recipe",
            images=["cake1.jpg", "cake2.jpg"],
            category=category,
            ingredients=["flour", "sugar", "cocoa", "eggs"],
            ingredient_quantities=["2 cups", "1 cup", "1/2 cup", "3 large"],
            instructions=["Mix dry ingredients", "Add wet ingredients", "Bake for 30 minutes"],
            nutrition=nutrition
        )

        return {
            'author': author,
            'category': category,
            'recipe': recipe,
            'nutrition': nutrition
        }


    def test_search_functionality(self, client):
        """Test search functionality"""
        # Test search by name
        response = client.get('/search/?q=cake')
        assert response.status_code == 200

        # Test search by category
        response = client.get('/search/?category=Desserts')
        assert response.status_code == 200

        # Test search by author
        response = client.get('/search/?author=Test Chef')
        assert response.status_code == 200

        # Test combined search
        response = client.get('/search/?q=chocolate&category=Desserts&sort=name')
        assert response.status_code == 200


    def test_authentication_flow(self, client):
        """Test authentication flow"""
        # Test unauthenticated user accessing protected pages
        response = client.get('/favorites/')
        assert response.status_code == 302  # Redirect to login page

        # Test registration page
        response = client.get('/auth/register')
        assert response.status_code == 200
        assert b'Register' in response.data

        # Test login page
        response = client.get('/auth/login')
        assert response.status_code == 200
        assert b'Login' in response.data




    def test_review_management(self, client):
        """Test review management"""
        # Login first
        client.post('/auth/login', data={
            'username': 'testuser',
            'password': 'password123'
        })

        # Add review
        response = client.post('/review/recipe/1/review', data={
            'rating': 4.0,
            'comment': 'Good recipe, easy to follow'
        })
        assert response.status_code == 302  # Redirect to recipe details

        # Edit review
        response = client.post('/review/review/1/edit', data={
            'rating': 5.0,
            'comment': 'Excellent recipe, highly recommended!'
        })
        assert response.status_code == 302  # Redirect to recipe details

        # Delete review
        response = client.post('/review/review/1/delete')
        assert response.status_code == 302  # Redirect to recipe details