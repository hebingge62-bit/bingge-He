""""test orm functions"""
import os
import sys
import pytest
from datetime import datetime
from recipe import create_app
from recipe.adapters.repository.orm import (
    db, AuthorORM, CategoryORM, NutritionORM, RecipeORM,
    RecipeImageORM, RecipeIngredientORM, RecipeInstructionORM,
    UserORM, ReviewORM, DomainConverter
)
from recipe.domainmodel.author import Author
from recipe.domainmodel.category import Category
from recipe.domainmodel.nutrition import Nutrition
from recipe.domainmodel.recipe import Recipe
from recipe.domainmodel.user import User
from recipe.domainmodel.review import Review

@pytest.fixture
def app():
    #Create test application
    import tempfile

    # create temporary database
    db_fd, db_path = tempfile.mkstemp()
    os.close(db_fd)

    os.environ['REPOSITORY'] = 'database'
    os.environ['FLASK_ENV'] = 'testing'
    app = create_app('testing')
    app.config['SQLALCHEMY_DATABASE_URI'] = f'sqlite:///{db_path}'

    # reinitialize the database
    with app.app_context():
        db.create_all()

    yield app

    # clean temporary file
    os.unlink(db_path)

@pytest.fixture
def sample_author():
    #create example auth
    return Author(1, "Test Author")

@pytest.fixture
def sample_category():
    """create sample category"""
    return Category("Test Category")

@pytest.fixture
def sample_nutrition():
    """create sample nutrition"""
    return Nutrition(1, 100.0, 5.0, 2.0, 10.0, 200.0, 15.0, 3.0, 8.0, 12.0)

@pytest.fixture
def sample_recipe(sample_author, sample_category, sample_nutrition):
    """create sample recipe"""
    return Recipe(
        recipe_id=1,
        name="Test Recipe",
        author=sample_author,
        cook_time=30,
        preparation_time=15,
        created_date=datetime.now(),
        description="Test recipe description",
        images=["image1.jpg", "image2.jpg"],
        category=sample_category,
        ingredient_quantities=["1 cup", "2 tbsp"],
        ingredients=["flour", "sugar"],
        rating=4.5,
        nutrition=sample_nutrition,
        servings="4",
        recipe_yield="1 cake",
        instructions=["Step 1", "Step 2"]
    )

@pytest.fixture
def sample_user():
    """create sample user"""
    user = User(1, "testuser", "test@example.com")
    user.set_password("password123")
    return user

def test_author_orm_conversion(app, sample_author):
    """test auth orm conversion"""
    with app.app_context():
        # domain model to orm
        author_orm = DomainConverter.author_to_orm(sample_author)
        assert author_orm.id == sample_author.id
        assert author_orm.name == sample_author.name

        # orm to domain model
        author_domain = DomainConverter.author_to_domain(author_orm)
        assert author_domain.id == sample_author.id
        assert author_domain.name == sample_author.name

def test_category_orm_conversion(app, sample_category):
    """tes category orm conversion"""
    with app.app_context():

        category_orm = DomainConverter.category_to_orm(sample_category)
        assert category_orm.name == sample_category.name


        category_domain = DomainConverter.category_to_domain(category_orm)
        assert category_domain.name == sample_category.name

def test_nutrition_orm_conversion(app, sample_nutrition):
    """test nutrition orm conversion"""
    with app.app_context():

        nutrition_orm = DomainConverter.nutrition_to_orm(sample_nutrition)
        assert nutrition_orm.id == sample_nutrition.id
        assert nutrition_orm.calories == sample_nutrition.calories
        assert nutrition_orm.fat == sample_nutrition.fat


        nutrition_domain = DomainConverter.nutrition_to_domain(nutrition_orm)
        assert nutrition_domain.id == sample_nutrition.id
        assert nutrition_domain.calories == sample_nutrition.calories
        assert nutrition_domain.fat == sample_nutrition.fat

def test_recipe_orm_conversion(app, sample_recipe):
    """test recipe orm conversion"""
    with app.app_context():

        recipe_orm = DomainConverter.recipe_to_orm(sample_recipe)
        assert recipe_orm.id == sample_recipe.id
        assert recipe_orm.name == sample_recipe.name
        assert recipe_orm.description == sample_recipe.description


        recipe_domain = DomainConverter.recipe_to_domain(recipe_orm)
        assert recipe_domain.id == sample_recipe.id
        assert recipe_domain.name == sample_recipe.name
        assert recipe_domain.description == sample_recipe.description

def test_user_orm_conversion(app, sample_user):
    """test user orm conversion"""
    with app.app_context():

        user_orm = DomainConverter.user_to_orm(sample_user)
        assert user_orm.id == sample_user.user_id
        assert user_orm.username == sample_user.username
        assert user_orm.email == sample_user.email


        user_domain = DomainConverter.user_to_domain(user_orm)
        assert user_domain.user_id == sample_user.user_id
        assert user_domain.username == sample_user.username
        assert user_domain.email == sample_user.email

if __name__ == "__main__":
    pytest.main([__file__])