import pytest
from recipe.adapters.repository.memory_repository import MemoryRepository
from recipe.domainmodel.recipe import Recipe
from recipe.domainmodel.author import Author
from recipe.domainmodel.category import Category
from recipe.domainmodel.nutrition import Nutrition
from unittest.mock import Mock


class TestMemoryRepository:

    @pytest.fixture
    def repository(self):
        return MemoryRepository()

    @pytest.fixture
    def sample_data(self):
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

        return {
            'authors': [author1, author2],
            'categories': [category1, category2],
            'recipes': [recipe1, recipe2, recipe3]
        }

    def test_add_and_get_recipe(self, repository, sample_data):
        recipe = sample_data['recipes'][0]
        repository.add_recipe(recipe)

        retrieved_recipe = repository.get_recipe(1)
        assert retrieved_recipe is not None
        assert retrieved_recipe.id == 1
        assert retrieved_recipe.name == "Apple Pie"

    def test_get_recipe_not_found(self, repository):
        recipe = repository.get_recipe(999)
        assert recipe is None

    def test_list_recipes(self, repository, sample_data):
        for recipe in sample_data['recipes']:
            repository.add_recipe(recipe)

        recipes = repository.list_recipes()
        assert len(recipes) == 3
        assert any(r.name == "Apple Pie" for r in recipes)
        assert any(r.name == "Chicken Curry" for r in recipes)
        assert any(r.name == "Chocolate Cake" for r in recipes)

    def test_add_and_get_category(self, repository, sample_data):
        category = sample_data['categories'][0]
        repository.add_category(category)

        retrieved_category = repository.get_category("Desserts")
        assert retrieved_category is not None
        assert retrieved_category.name == "Desserts"

    def test_get_category_not_found(self, repository):
        category = repository.get_category("NonExistent")
        assert category is None

    def test_list_categories(self, repository, sample_data):
        for category in sample_data['categories']:
            repository.add_category(category)

        categories = repository.list_categories()
        assert len(categories) == 2
        assert any(c.name == "Desserts" for c in categories)
        assert any(c.name == "Main Course" for c in categories)

    def test_add_and_get_author(self, repository, sample_data):
        author = sample_data['authors'][0]
        repository.add_author(author)

        retrieved_author = repository.get_author(1)
        assert retrieved_author is not None
        assert retrieved_author.id == 1
        assert retrieved_author.name == "Alice"

    def test_get_author_not_found(self, repository):
        author = repository.get_author(999)
        assert author is None

    def test_list_authors(self, repository, sample_data):
        for author in sample_data['authors']:
            repository.add_author(author)

        authors = repository.list_authors()
        assert len(authors) == 2
        assert any(a.name == "Alice" for a in authors)
        assert any(a.name == "Bob" for a in authors)

    def test_load_data_from_csv_reader(self, repository):
        mock_csv_reader = Mock()
        mock_csv_reader.read_all_recipes.return_value = []

        repository.load_data(mock_csv_reader)

        assert len(repository.list_recipes()) == 0
        assert len(repository.list_categories()) == 0
        assert len(repository.list_authors()) == 0