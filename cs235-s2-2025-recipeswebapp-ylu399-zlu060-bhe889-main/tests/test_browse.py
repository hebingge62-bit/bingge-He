import pytest
from recipe.services.recipe_service import RecipeService
from unittest.mock import Mock


@pytest.fixture
def mock_recipes():
    from recipe.domainmodel.recipe import Recipe
    from recipe.domainmodel.author import Author
    from recipe.domainmodel.category import Category
    from datetime import datetime

    author1 = Author(1, "Alice")
    author2 = Author(2, "Bob")
    category1 = Category("Desserts")
    category2 = Category("Main Course")

    recipe1 = Recipe(1, "Apple Pie", author1, cook_time=60, preparation_time=30,
                     description="Delicious apple pie", category=category1)
    recipe2 = Recipe(2, "Chicken Curry", author2, cook_time=45, preparation_time=20,
                     description="Spicy chicken curry", category=category2)
    recipe3 = Recipe(3, "Chocolate Cake", author1, cook_time=30, preparation_time=15,
                     description="Rich chocolate cake", category=category1)

    return [recipe1, recipe2, recipe3]


@pytest.fixture
def service():
    mock_repo = Mock()
    return RecipeService(mock_repo)


class TestSortRecipes:

    def test_sort_by_name_asc(self, mock_recipes, service):
        sorted_recipes = service._sort_recipes(mock_recipes, "name", "asc")

        assert len(sorted_recipes) == 3
        assert sorted_recipes[0].name == "Apple Pie"
        assert sorted_recipes[1].name == "Chicken Curry"
        assert sorted_recipes[2].name == "Chocolate Cake"

    def test_sort_by_name_desc(self, mock_recipes, service):
        sorted_recipes = service._sort_recipes(mock_recipes, "name", "desc")

        assert len(sorted_recipes) == 3
        assert sorted_recipes[0].name == "Chocolate Cake"
        assert sorted_recipes[1].name == "Chicken Curry"
        assert sorted_recipes[2].name == "Apple Pie"

    def test_sort_by_author_asc(self, mock_recipes, service):
        sorted_recipes = service._sort_recipes(mock_recipes, "author", "asc")

        assert len(sorted_recipes) == 3
        assert sorted_recipes[0].author.name == "Alice"
        assert sorted_recipes[1].author.name == "Alice"
        assert sorted_recipes[2].author.name == "Bob"

    def test_sort_by_cook_time_asc(self, mock_recipes, service):
        sorted_recipes = service._sort_recipes(mock_recipes, "cook_time", "asc")

        assert len(sorted_recipes) == 3
        assert sorted_recipes[0].cook_time == 30
        assert sorted_recipes[1].cook_time == 45
        assert sorted_recipes[2].cook_time == 60

    def test_sort_by_preparation_time_desc(self, mock_recipes, service):
        sorted_recipes = service._sort_recipes(mock_recipes, "preparation_time", "desc")

        assert len(sorted_recipes) == 3
        assert sorted_recipes[0].preparation_time == 30
        assert sorted_recipes[1].preparation_time == 20
        assert sorted_recipes[2].preparation_time == 15

    def test_sort_by_created_date_asc(self, mock_recipes, service):
        sorted_recipes = service._sort_recipes(mock_recipes, "created_date", "asc")

        assert len(sorted_recipes) == 3
        assert sorted_recipes[0].date <= sorted_recipes[1].date
        assert sorted_recipes[1].date <= sorted_recipes[2].date

    def test_sort_empty_list(self, service):
        sorted_recipes = service._sort_recipes([], "name", "asc")
        assert sorted_recipes == []

    def test_sort_invalid_field(self, mock_recipes, service):
        sorted_recipes = service._sort_recipes(mock_recipes, "invalid_field", "asc")

        assert len(sorted_recipes) == 3
        assert sorted_recipes[0].name == "Apple Pie"


class TestPaginate:

    def test_basic_pagination(self, mock_recipes, service):
        result = service._paginate(mock_recipes, 1, 2)

        assert len(result["items"]) == 2
        assert result["page"] == 1
        assert result["pages"] == 2
        assert result["total"] == 3
        assert result["has_prev"] == False
        assert result["has_next"] == True
        assert result["prev_page"] == None
        assert result["next_page"] == 2

    def test_multiple_pages(self, mock_recipes, service):
        result = service._paginate(mock_recipes, 2, 2)

        assert len(result["items"]) == 1
        assert result["page"] == 2
        assert result["pages"] == 2
        assert result["total"] == 3
        assert result["has_prev"] == True
        assert result["has_next"] == False
        assert result["prev_page"] == 1
        assert result["next_page"] == None

    def test_page_out_of_range(self, mock_recipes, service):
        result = service._paginate(mock_recipes, 5, 2)

        assert result["items"] == []
        assert result["page"] == 5
        assert result["pages"] == 2
        assert result["total"] == 3

    def test_empty_list(self, service):
        result = service._paginate([], 1, 10)

        assert result["items"] == []
        assert result["page"] == 1
        assert result["pages"] == 0
        assert result["total"] == 0


class TestListRecipes:

    def test_list_recipes_with_sorting_and_pagination(self, mock_recipes, service):
        service.repository.list_recipes.return_value = mock_recipes

        result = service.get_all_recipes(1, 2, "name", "asc")

        assert len(result["items"]) == 2
        assert result["items"][0].name == "Apple Pie"
        assert result["items"][1].name == "Chicken Curry"
        assert result["page"] == 1
        assert result["pages"] == 2
        assert result["total"] == 3