import pytest
from recipe.adapters.repository.memory_repository import MemoryRepository
from recipe.domainmodel.recipe import Recipe
from recipe.domainmodel.author import Author
from recipe.domainmodel.category import Category
from recipe.domainmodel.user import User
from recipe.domainmodel.review import Review
from recipe.domainmodel.nutrition import Nutrition


class TestMemoryRepository:

    @pytest.fixture
    def repository(self):
        return MemoryRepository()

    @pytest.fixture
    def sample_author(self):
        return Author(1, "Test Author")

    @pytest.fixture
    def sample_category(self):
        return Category("Test Category")

    @pytest.fixture
    def sample_user(self):
        user = User(1, "testuser", "test@example.com")
        user.set_password("password123")
        return user

    @pytest.fixture
    def sample_recipe(self, sample_author, sample_category):
        return Recipe(1, "Test Recipe", sample_author, category=sample_category)

    def test_add_and_get_recipe(self, repository, sample_recipe):
        """Test adding and getting recipe"""
        repository.add_recipe(sample_recipe)

        retrieved_recipe = repository.get_recipe(1)
        assert retrieved_recipe == sample_recipe

        recipes = repository.list_recipes()
        assert len(recipes) == 1
        assert sample_recipe in recipes

    def test_add_and_get_author(self, repository, sample_author):
        """Test adding and getting author"""
        repository.add_author(sample_author)

        retrieved_author = repository.get_author(1)
        assert retrieved_author == sample_author

        authors = repository.list_authors()
        assert len(authors) == 1
        assert sample_author in authors

    def test_add_and_get_category(self, repository, sample_category):
        """Test adding and getting category"""
        repository.add_category(sample_category)

        retrieved_category = repository.get_category("Test Category")
        assert retrieved_category == sample_category

        categories = repository.list_categories()
        assert len(categories) == 1
        assert sample_category in categories

    def test_add_and_get_user(self, repository, sample_user):
        """Test adding and getting user"""
        repository.add_user(sample_user)

        retrieved_user = repository.get_user(1)
        assert retrieved_user == sample_user

        retrieved_by_username = repository.get_user_by_username("testuser")
        assert retrieved_by_username == sample_user

        retrieved_by_email = repository.get_user_by_email("test@example.com")
        assert retrieved_by_email == sample_user

        users = repository.list_users()
        assert len(users) == 1
        assert sample_user in users

    def test_get_next_user_id(self, repository):
        """Test getting next user ID"""
        assert repository.get_next_user_id() == 1
        assert repository.get_next_user_id() == 2
        assert repository.get_next_user_id() == 3

    def test_add_and_get_review(self, repository, sample_user, sample_recipe):
        """Test adding and getting review"""
        review = Review(1, sample_user, sample_recipe, 4.5, "Great recipe!")
        repository.add_review(review)

        retrieved_review = repository.get_review(1)
        assert retrieved_review == review

        reviews = repository.list_reviews()
        assert len(reviews) == 1
        assert review in reviews

    def test_remove_review(self, repository, sample_user, sample_recipe):
        """Test removing review"""
        review = Review(1, sample_user, sample_recipe, 4.5, "Great recipe!")
        repository.add_review(review)

        repository.remove_review(review)

        retrieved_review = repository.get_review(1)
        assert retrieved_review is None

        reviews = repository.list_reviews()
        assert len(reviews) == 0

    def test_get_next_review_id(self, repository):
        """Test getting next review ID"""
        assert repository.get_next_review_id() == 1
        assert repository.get_next_review_id() == 2
        assert repository.get_next_review_id() == 3

    def test_recipe_with_nutrition(self, repository, sample_author):
        """Test recipe with nutrition"""
        nutrition = Nutrition(1, calories=300.0, fat=10.0, protein=20.0)
        recipe = Recipe(1, "Healthy Recipe", sample_author, nutrition=nutrition)

        repository.add_recipe(recipe)

        retrieved_recipe = repository.get_recipe(1)
        assert retrieved_recipe.nutrition == nutrition
        assert retrieved_recipe.nutrition.calories == 300.0

    def test_recipe_with_images(self, repository, sample_author):
        """Test recipe with images"""
        images = ["image1.jpg", "image2.jpg", "image3.jpg"]
        recipe = Recipe(1, "Recipe with Images", sample_author, images=images)

        repository.add_recipe(recipe)

        retrieved_recipe = repository.get_recipe(1)
        assert retrieved_recipe.images == images
        assert len(retrieved_recipe.images) == 3

    def test_recipe_with_ingredients(self, repository, sample_author):
        """Test recipe with ingredients"""
        ingredients = ["flour", "sugar", "eggs"]
        quantities = ["2 cups", "1 cup", "3 large"]
        recipe = Recipe(1, "Recipe with Ingredients", sample_author,
                        ingredients=ingredients, ingredient_quantities=quantities)

        repository.add_recipe(recipe)

        retrieved_recipe = repository.get_recipe(1)
        assert retrieved_recipe.ingredients == ingredients
        assert retrieved_recipe.ingredient_quantities == quantities

    def test_recipe_with_instructions(self, repository, sample_author):
        """Test recipe with instructions"""
        instructions = ["Mix ingredients", "Bake for 30 minutes", "Let cool"]
        recipe = Recipe(1, "Recipe with Instructions", sample_author,
                        instructions=instructions)

        repository.add_recipe(recipe)

        retrieved_recipe = repository.get_recipe(1)
        assert retrieved_recipe.instructions == instructions

    def test_empty_repository(self, repository):
        """Test empty repository"""
        assert len(repository.list_recipes()) == 0
        assert len(repository.list_authors()) == 0
        assert len(repository.list_categories()) == 0
        assert len(repository.list_users()) == 0
        assert len(repository.list_reviews()) == 0

        assert repository.get_recipe(999) is None
        assert repository.get_author(999) is None
        assert repository.get_category("Non-existent") is None
        assert repository.get_user(999) is None
        assert repository.get_review(999) is None