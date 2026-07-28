"""Test the functionality of the database repository"""
import os
import sys
import pytest
from datetime import datetime
from recipe import create_app
from recipe.adapters.repository.database_repository import DatabaseRepository
from recipe.adapters.repository.orm import (
    db, AuthorORM, CategoryORM, NutritionORM, RecipeORM,
    RecipeImageORM, RecipeIngredientORM, RecipeInstructionORM,
    UserORM, ReviewORM
)
from recipe.domainmodel.author import Author
from recipe.domainmodel.category import Category
from recipe.domainmodel.nutrition import Nutrition
from recipe.domainmodel.recipe import Recipe
from recipe.domainmodel.user import User
from recipe.domainmodel.review import Review

@pytest.fixture
def app():
    """Create a test application"""
    import tempfile
    import random

    # Create a temporary database file  avoid conflicts
    random_suffix = random.randint(10000, 99999)
    db_fd, db_path = tempfile.mkstemp(suffix=f'_{random_suffix}.db')
    os.close(db_fd)

    os.environ['REPOSITORY'] = 'database'
    os.environ['FLASK_ENV'] = 'testing'
    app = create_app('testing')
    app.config['SQLALCHEMY_DATABASE_URI'] = f'sqlite:///{db_path}'

    # Reinitialize the database
    with app.app_context():
        from recipe.adapters.repository.orm import db
        db.create_all()
        try:
            db.session.query(db.Model).delete()
            db.session.commit()
        except:
            pass

    yield app


    try:
        os.unlink(db_path)
    except:
        pass

@pytest.fixture
def repository(app):
    """Create a database repository"""
    return DatabaseRepository(app)

def test_add_and_get_author(repository, app):
    """Test adding and obtaining authors"""
    with app.app_context():
        author = Author(1, "Test Author")
        repository.add_author(author)

        retrieved_author = repository.get_author(1)
        assert retrieved_author is not None
        assert retrieved_author.name == "Test Author"

def test_add_and_get_category(repository, app):
    """Test the addition and acquisition of categories"""
    with app.app_context():
        category = Category("Test Category")
        repository.add_category(category)

        retrieved_category = repository.get_category("Test Category")
        assert retrieved_category is not None
        assert retrieved_category.name == "Test Category"

def test_add_and_get_recipe(repository, app):
    """test add and get recipes"""
    with app.app_context():
        # add the author and categor
        author = Author(1, "Test Author")
        category = Category("Test Category")
        nutrition = Nutrition(1, 100.0, 5.0, 2.0, 10.0, 200.0, 15.0, 3.0, 8.0, 12.0)

        repository.add_author(author)
        repository.add_category(category)

        # create recipe
        recipe = Recipe(
            recipe_id=1,
            name="Test Recipe",
            author=author,
            cook_time=30,
            preparation_time=15,
            created_date=datetime.now(),
            description="Test recipe description",
            images=["image1.jpg", "image2.jpg"],
            category=category,
            ingredient_quantities=["1 cup", "2 tbsp"],
            ingredients=["flour", "sugar"],
            rating=4.5,
            nutrition=nutrition,
            servings="4",
            recipe_yield="1 cake",
            instructions=["Step 1", "Step 2"]
        )

        repository.add_recipe(recipe)

        retrieved_recipe = repository.get_recipe(1)
        assert retrieved_recipe is not None
        assert retrieved_recipe.name == "Test Recipe"
        assert retrieved_recipe.author.name == "Test Author"
        assert retrieved_recipe.category.name == "Test Category"

def test_add_and_get_user(repository, app):
    """Test adding and acquiring users"""
    with app.app_context():
        user = User(1, "testuser", "test@example.com")
        user.set_password("password123")
        repository.add_user(user)

        retrieved_user = repository.get_user(1)
        assert retrieved_user is not None
        assert retrieved_user.username == "testuser"
        assert retrieved_user.email == "test@example.com"
        assert retrieved_user.check_password("password123")

def test_user_authentication(repository, app):
    """test adding and acquiring users"""
    with app.app_context():
        user = User(1, "testuser", "test@example.com")
        user.set_password("password123")
        repository.add_user(user)

        # check correct
        authenticated_user = repository.get_user_by_username("testuser")
        assert authenticated_user is not None
        assert authenticated_user.check_password("password123")

        # check wrong
        assert not authenticated_user.check_password("wrongpassword")

def test_add_and_get_review(repository, app):
    """test adding and acquiring reviews"""
    with app.app_context():

        user = User(1, "testuser", "test@example.com")
        user.set_password("password123")
        repository.add_user(user)

        author = Author(1, "Test Author")
        repository.add_author(author)

        recipe = Recipe(
            recipe_id=1,
            name="Test Recipe",
            author=author,
            cook_time=30,
            preparation_time=15,
            created_date=datetime.now(),
            description="Test recipe description",
            images=[],
            category=None,
            ingredient_quantities=[],
            ingredients=[],
            rating=None,
            nutrition=None,
            servings="4",
            recipe_yield="1 cake",
            instructions=[]
        )
        repository.add_recipe(recipe)


        review = Review(1, user, recipe, 4.5, "Great recipe!")
        repository.add_review(review)

        retrieved_review = repository.get_review(1)
        assert retrieved_review is not None
        assert retrieved_review.rating == 4.5
        assert retrieved_review.comment == "Great recipe!"
        assert retrieved_review.user.username == "testuser"
        assert retrieved_review.recipe.name == "Test Recipe"


def test_search_recipes(repository, app):

    with app.app_context():

        author1 = Author(1, "John Doe")
        author2 = Author(2, "Jane Smith")
        repository.add_author(author1)
        repository.add_author(author2)

        recipe1 = Recipe(
            recipe_id=1,
            name="Recipe 1",
            author=author1,
            cook_time=30,
            preparation_time=15,
            created_date=datetime.now(),
            description="Recipe by John",
            images=[],
            category=None,
            ingredient_quantities=[],
            ingredients=[],
            rating=None,
            nutrition=None,
            servings="4",
            recipe_yield="1 cake",
            instructions=[]
        )

        recipe2 = Recipe(
            recipe_id=2,
            name="Recipe 2",
            author=author2,
            cook_time=30,
            preparation_time=15,
            created_date=datetime.now(),
            description="Recipe by Jane",
            images=[],
            category=None,
            ingredient_quantities=[],
            ingredients=[],
            rating=None,
            nutrition=None,
            servings="4",
            recipe_yield="1 cake",
            instructions=[]
        )

        repository.add_recipe(recipe1)
        repository.add_recipe(recipe2)


        from recipe.services.recipe_service import RecipeService
        service = RecipeService(repository)
        results = service.search_recipes(author="John Doe")

        assert len(results) == 1
        assert results[0].name == "Recipe 1"
        assert results[0].author.name == "John Doe"

def test_list_all_recipes(repository, app):
    """test get all recipes"""
    with app.app_context():

        author = Author(1, "Test Author")
        repository.add_author(author)

        recipe1 = Recipe(
            recipe_id=1,
            name="Recipe 1",
            author=author,
            cook_time=30,
            preparation_time=15,
            created_date=datetime.now(),
            description="Test recipe 1",
            images=[],
            category=None,
            ingredient_quantities=[],
            ingredients=[],
            rating=None,
            nutrition=None,
            servings="4",
            recipe_yield="1 cake",
            instructions=[]
        )

        recipe2 = Recipe(
            recipe_id=2,
            name="Recipe 2",
            author=author,
            cook_time=30,
            preparation_time=15,
            created_date=datetime.now(),
            description="Test recipe 2",
            images=[],
            category=None,
            ingredient_quantities=[],
            ingredients=[],
            rating=None,
            nutrition=None,
            servings="4",
            recipe_yield="1 cake",
            instructions=[]
        )

        repository.add_recipe(recipe1)
        repository.add_recipe(recipe2)

        all_recipes = repository.list_recipes()
        assert len(all_recipes) >= 2

        recipe_names = [recipe.name for recipe in all_recipes]
        assert "Recipe 1" in recipe_names
        assert "Recipe 2" in recipe_names

def test_remove_review(repository, app):
    """test removing a review"""
    with app.app_context():

        user = User(1, "testuser", "test@example.com")
        user.set_password("password123")
        repository.add_user(user)

        author = Author(1, "Test Author")
        repository.add_author(author)

        recipe = Recipe(
            recipe_id=1,
            name="Test Recipe",
            author=author,
            cook_time=30,
            preparation_time=15,
            created_date=datetime.now(),
            description="Test recipe description",
            images=[],
            category=None,
            ingredient_quantities=[],
            ingredients=[],
            rating=None,
            nutrition=None,
            servings="4",
            recipe_yield="1 cake",
            instructions=[]
        )
        repository.add_recipe(recipe)


        review = Review(1, user, recipe, 4.5, "Great recipe!")
        repository.add_review(review)


        retrieved_review = repository.get_review(1)
        assert retrieved_review is not None


        repository.remove_review(review)


        deleted_review = repository.get_review(1)
        assert deleted_review is None

if __name__ == "__main__":
    pytest.main([__file__])
