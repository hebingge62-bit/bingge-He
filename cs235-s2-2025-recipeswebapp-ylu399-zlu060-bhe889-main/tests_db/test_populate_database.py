"""test_populate_database"""
import os
import sys
import pytest
from recipe import create_app
from recipe.adapters.datareader.csvdatareader import CSVDataReader
from recipe.adapters.repository.orm import (
    db, AuthorORM, CategoryORM, NutritionORM, RecipeORM,
    RecipeImageORM, RecipeIngredientORM, RecipeInstructionORM,
    UserORM, ReviewORM
)

@pytest.fixture
def app():
    import tempfile

    db_fd, db_path = tempfile.mkstemp()
    os.close(db_fd)

    os.environ['REPOSITORY'] = 'database'
    os.environ['FLASK_ENV'] = 'testing'
    app = create_app('testing')
    app.config['SQLALCHEMY_DATABASE_URI'] = f'sqlite:///{db_path}'

    with app.app_context():
        db.create_all()

    yield app

    os.unlink(db_path)

@pytest.fixture
def client(app):
    return app.test_client()

def test_database_creation(app):
    with app.app_context():

        inspector = db.inspect(db.engine)
        tables = inspector.get_table_names()

        expected_tables = [
            'authors', 'categories', 'nutrition', 'recipes',
            'recipe_images', 'recipe_ingredients', 'recipe_instructions',
            'users', 'reviews'
        ]

        for table in expected_tables:
            assert table in tables, f"Table {table} not create"

def test_database_population(app):
    """test database data padding"""
    with app.app_context():
        # Check whether the data has been successfully filled in
        assert AuthorORM.query.count() > 0, "The author's data is not filled in"
        assert CategoryORM.query.count() > 0, "The classification data is not filled in"
        assert NutritionORM.query.count() > 0, "The nutrition information data has not been filled in"
        assert RecipeORM.query.count() > 0, "The recipe data is not filled in"
        assert RecipeImageORM.query.count() > 0, "The recipe image data is not filled in"
        assert RecipeIngredientORM.query.count() > 0, "The recipe ingredient data is not filled in"
        assert RecipeInstructionORM.query.count() > 0, "The data for the recipe preparation steps has not been filled in"

def test_data_relationships(app):

    """test database data relationship."""
    with app.app_context():
        # test recipe to auth
        recipe = RecipeORM.query.first()
        assert recipe is not None, "The recipe was not found."
        assert recipe.author is not None, "The recipe has no associated author"

        # test recipe to category
        if recipe.category:
            assert recipe.category.name is not None, "The category name is empty."

        # Test the relationship between recipes and nutritional information
        if recipe.nutrition:
            assert recipe.nutrition.calories is not None, "The calorie content of the nutrition information is blank"




if __name__ == "__main__":
    pytest.main([__file__])