"""Simplified database tests"""
import os
import sys
import pytest
import random
from datetime import datetime
from recipe import create_app
from recipe.adapters.repository.database_repository import DatabaseRepository
from recipe.domainmodel.author import Author
from recipe.domainmodel.recipe import Recipe
from recipe.domainmodel.user import User
from recipe.domainmodel.review import Review

@pytest.fixture
def app():
    """Create test app"""
    import tempfile

    # Create temporary database avoid conflicts
    random_suffix = random.randint(10000, 99999)
    db_fd, db_path = tempfile.mkstemp(suffix=f'_{random_suffix}.db')
    os.close(db_fd)

    os.environ['REPOSITORY'] = 'database'
    os.environ['FLASK_ENV'] = 'testing'
    app = create_app('testing')
    app.config['SQLALCHEMY_DATABASE_URI'] = f'sqlite:///{db_path}'

    # reinitialize the database
    with app.app_context():
        from recipe.adapters.repository.orm import db
        db.create_all()
        # ensure the database is empty
        try:
            db.session.query(db.Model).delete()
            db.session.commit()
        except:
            pass

    yield app

    # Clean up temporary file
    try:
        os.unlink(db_path)
    except:
        pass

@pytest.fixture
def repository(app):
    """create database repository"""
    return DatabaseRepository(app)

def test_basic_operations(repository, app):
    """test basic database operations"""
    with app.app_context():
        # use random ID to avoid conflicts
        random_id = random.randint(10000, 99999)

        # create user
        user = User(random_id, f"test user{random_id}", f"test{random_id}@example.com")
        user.set_password("password123")
        repository.add_user(user)

        # verify user is saved
        retrieved_user = repository.get_user(random_id)
        assert retrieved_user is not None
        assert retrieved_user.username == f"test user{random_id}"

        # create author
        author = Author(random_id, f"Test Author {random_id}")
        repository.add_author(author)

        # verify author is saved
        retrieved_author = repository.get_author(random_id)
        assert retrieved_author is not None
        assert retrieved_author.name == f"Test Author {random_id}"

        # create recipe
        recipe = Recipe(
            recipe_id=random_id,
            name=f"Test Recipe {random_id}",
            author=author,
            cook_time=30,
            preparation_time=15,
            created_date=datetime.now(),
            description=f"Test recipe description {random_id}",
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

        # verify recipe is saved
        retrieved_recipe = repository.get_recipe(random_id)
        assert retrieved_recipe is not None
        assert retrieved_recipe.name == f"Test Recipe {random_id}"

        # create review
        review = Review(random_id, user, recipe, 4.5, "Great recipe!")
        repository.add_review(review)

        # verify review is saved
        retrieved_review = repository.get_review(random_id)
        assert retrieved_review is not None
        assert retrieved_review.rating == 4.5
        assert retrieved_review.comment == "Great recipe!"

def test_user_authentication(repository, app):
    """test user authentication"""
    with app.app_context():
        random_id = random.randint(20000, 29999)

        # create user
        user = User(random_id, f"test user{random_id}", f"test{random_id}@example.com")
        user.set_password("password123")
        repository.add_user(user)

        # test search by username
        found_user = repository.get_user_by_username(f"test user{random_id}")
        assert found_user is not None
        assert found_user.username == f"test user{random_id}"

        # test search by email
        found_user_by_email = repository.get_user_by_email(f"test{random_id}@example.com")
        assert found_user_by_email is not None
        assert found_user_by_email.email == f"test{random_id}@example.com"

        # test password validation
        assert found_user.check_password("password123")
        assert not found_user.check_password("wrong password")

if __name__ == "__main__":
    pytest.main([__file__])