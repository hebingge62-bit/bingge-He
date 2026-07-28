"""testing favourite functionality - simple"""
import os
import sys
import pytest
import random
from datetime import datetime
from recipe import create_app
from recipe.adapters.repository.database_repository import DatabaseRepository
from recipe.services.favourite_service import FavouriteService
from recipe.domainmodel.author import Author
from recipe.domainmodel.recipe import Recipe
from recipe.domainmodel.user import User
from recipe.domainmodel.favourite import Favourite


@pytest.fixture
def app():
    import tempfile

    # create temporary file
    db_fd, db_path = tempfile.mkstemp()
    os.close(db_fd)

    os.environ['REPOSITORY'] = 'database'
    os.environ['FLASK_ENV'] = 'testing'
    app = create_app('testing')
    app.config['SQLALCHEMY_DATABASE_URI'] = f'sqlite:///{db_path}'

    with app.app_context():
        from recipe.adapters.repository.orm import db
        db.create_all()

    yield app

    os.unlink(db_path)


@pytest.fixture
def repository(app):
    return DatabaseRepository(app)


@pytest.fixture
def favourite_service(repository):
    return FavouriteService(repository)


@pytest.fixture
def sample_user():
    random_id = random.randint(10000, 99999)
    user = User(random_id, f"testuser{random_id}", f"test{random_id}@example.com")
    user.set_password("password123")
    return user


@pytest.fixture
def sample_recipe():
    random_id = random.randint(10000, 99999)
    author = Author(random_id, f"Test Author {random_id}")
    return Recipe(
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


def test_add_favourite(repository, favourite_service, sample_user, sample_recipe, app):
    with app.app_context():
        # first add user and recipe
        repository.add_user(sample_user)
        repository.add_author(sample_recipe.author)
        repository.add_recipe(sample_recipe)

        # add favourite
        favourite = favourite_service.add_favourite(sample_user, sample_recipe)

        assert favourite is not None
        assert favourite.user == sample_user
        assert favourite.recipe == sample_recipe

        # test if in favourite
        assert favourite_service.is_favourited(sample_user, sample_recipe)


def test_remove_favourite(repository, favourite_service, sample_user, sample_recipe, app):
    with app.app_context():
        # first add user and recipe
        repository.add_user(sample_user)
        repository.add_author(sample_recipe.author)
        repository.add_recipe(sample_recipe)

        # add favourite
        favourite_service.add_favourite(sample_user, sample_recipe)
        assert favourite_service.is_favourited(sample_user, sample_recipe)

        # remove favourite
        favourite_service.remove_favourite(sample_user, sample_recipe)
        assert not favourite_service.is_favourited(sample_user, sample_recipe)


def test_toggle_favourite(repository, favourite_service, sample_user, sample_recipe, app):
    with app.app_context():
        # first add user and recipe
        repository.add_user(sample_user)
        repository.add_author(sample_recipe.author)
        repository.add_recipe(sample_recipe)

        # initial state : not in favourite
        assert not favourite_service.is_favourited(sample_user, sample_recipe)

        # toggle : in favourite
        favourite_service.toggle_favourite(sample_user, sample_recipe)
        assert favourite_service.is_favourited(sample_user, sample_recipe)

        # toggle again : remove from favourite
        favourite_service.toggle_favourite(sample_user, sample_recipe)
        assert not favourite_service.is_favourited(sample_user, sample_recipe)


def test_duplicate_favourite_error(repository, favourite_service, sample_user, sample_recipe, app):
    with app.app_context():
        # first add user and recipe
        repository.add_user(sample_user)
        repository.add_author(sample_recipe.author)
        repository.add_recipe(sample_recipe)

        # add favourite
        favourite_service.add_favourite(sample_user, sample_recipe)

        # try to add multiple times, throw error
        with pytest.raises(ValueError):
            favourite_service.add_favourite(sample_user, sample_recipe)


def test_remove_nonexistent_favourite_error(repository, favourite_service, sample_user, sample_recipe, app):
    with app.app_context():
        # first add user and recipe
        repository.add_user(sample_user)
        repository.add_author(sample_recipe.author)
        repository.add_recipe(sample_recipe)

        # try to remove nonexistent recipe, throw error
        with pytest.raises(ValueError):
            favourite_service.remove_favourite(sample_user, sample_recipe)


def test_get_favourite_count(repository, favourite_service, sample_user, sample_recipe, app):
    with app.app_context():
        # add user and recipe
        repository.add_user(sample_user)
        repository.add_author(sample_recipe.author)
        repository.add_recipe(sample_recipe)

        # set initial to 0
        count = favourite_service.get_favourite_count(sample_recipe)
        assert count == 0

        # add favourite
        favourite_service.add_favourite(sample_user, sample_recipe)
        count = favourite_service.get_favourite_count(sample_recipe)
        assert count == 1


if __name__ == "__main__":
    pytest.main([__file__])