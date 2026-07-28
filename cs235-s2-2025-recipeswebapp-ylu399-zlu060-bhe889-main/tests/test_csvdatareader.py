import pytest
import tempfile
import csv
import os
from recipe.adapters.datareader.csvdatareader import CSVDataReader
from recipe.domainmodel.recipe import Recipe
from recipe.domainmodel.author import Author
from recipe.domainmodel.category import Category
from recipe.domainmodel.nutrition import Nutrition


@pytest.fixture
def sample_csv_data():
    return [
        {
            "RecipeId": "1",
            "Name": "Apple Pie",
            "AuthorId": "101",
            "AuthorName": "Alice Smith",
            "CookTime": "60",
            "PrepTime": "30",
            "DatePublished": "2023-01-15",
            "Description": "Delicious homemade apple pie",
            "Images": "['image1.jpg', 'image2.jpg']",
            "RecipeCategory": "Desserts",
            "RecipeIngredientQuantities": "['2 cups', '1 cup']",
            "RecipeIngredientParts": "['flour', 'sugar']",
            "RecipeInstructions": "['Mix ingredients', 'Bake at 350F']",
            "RecipeServings": "8",
            "RecipeYield": "1 pie",
            "Calories": "300.0",
            "FatContent": "10.0",
            "SaturatedFatContent": "5.0",
            "CarbohydrateContent": "50.0",
            "FiberContent": "200.0",
            "SugarContent": "30.0",
            "ProteinContent": "5.0",
            "SodiumContent": "20.0",
            "CholesterolContent": "8.0"
        },
        {
            "RecipeId": "2",
            "Name": "Chicken Curry",
            "AuthorId": "102",
            "AuthorName": "Bob Johnson",
            "CookTime": "45",
            "PrepTime": "20",
            "DatePublished": "2023-02-10",
            "Description": "Spicy chicken curry",
            "Images": "['curry.jpg']",
            "RecipeCategory": "Main Course",
            "RecipeIngredientQuantities": "['1 lb', '2 tbsp']",
            "RecipeIngredientParts": "['chicken', 'curry powder']",
            "RecipeInstructions": "['Cook chicken', 'Add spices']",
            "RecipeServings": "4",
            "RecipeYield": "4 servings",
            "Calories": "450.0",
            "FatContent": "15.0",
            "SaturatedFatContent": "8.0",
            "CarbohydrateContent": "60.0",
            "FiberContent": "300.0",
            "SugarContent": "40.0",
            "ProteinContent": "8.0",
            "SodiumContent": "25.0",
            "CholesterolContent": "12.0"
        }
    ]


@pytest.fixture
def temp_csv_file(sample_csv_data):
    with tempfile.NamedTemporaryFile(mode='w', delete=False, newline='', encoding='utf-8') as f:
        if sample_csv_data:
            writer = csv.DictWriter(f, fieldnames=sample_csv_data[0].keys())
            writer.writeheader()
            writer.writerows(sample_csv_data)
        return f.name


class TestCSVDataReader:

    def test_init(self):
        reader = CSVDataReader("test.csv")
        assert reader.csv_path.name == "test.csv"
        assert reader._authors_cache == {}
        assert reader._categories_cache == {}

    def test_read_csv_file_success(self, temp_csv_file, sample_csv_data):
        reader = CSVDataReader(temp_csv_file)
        data = reader.read_csv_file()

        assert len(data) == 2
        assert data[0]["Name"] == "Apple Pie"
        assert data[1]["Name"] == "Chicken Curry"

        os.unlink(temp_csv_file)

    def test_read_csv_file_not_found(self):
        reader = CSVDataReader("nonexistent.csv")
        with pytest.raises(FileNotFoundError):
            reader.read_csv_file()

    def test_parse_int_valid(self):
        reader = CSVDataReader("test.csv")
        assert reader.parse_int("123") == 123
        assert reader.parse_int("0") == 0
        assert reader.parse_int("-5") == -5

    def test_parse_int_invalid(self):
        reader = CSVDataReader("test.csv")
        assert reader.parse_int("abc") == 0
        assert reader.parse_int("") == 0
        assert reader.parse_int(None) == 0

    def test_parse_float_valid(self):
        reader = CSVDataReader("test.csv")
        assert reader.parse_float("123.45") == 123.45
        assert reader.parse_float("0.0") == 0.0
        assert reader.parse_float("-5.5") == -5.5

    def test_parse_float_invalid(self):
        reader = CSVDataReader("test.csv")
        assert reader.parse_float("abc") == 0.0
        assert reader.parse_float("") == 0.0
        assert reader.parse_float(None) == 0.0

    def test_parse_date_valid(self):
        reader = CSVDataReader("test.csv")
        from datetime import datetime

        date = reader.parse_date("2023-01-15")
        assert isinstance(date, datetime)
        assert date.year == 2023
        assert date.month == 1
        assert date.day == 15

    def test_parse_date_invalid(self):
        reader = CSVDataReader("test.csv")
        date = reader.parse_date("invalid-date")
        assert date is None

    def test_parse_list_string_valid(self):
        reader = CSVDataReader("test.csv")
        result = reader.parse_list_string("['item1', 'item2', 'item3']")
        assert result == ["item1", "item2", "item3"]

    def test_parse_list_string_invalid(self):
        reader = CSVDataReader("test.csv")
        result = reader.parse_list_string("invalid")
        assert result == []

    def test_get_or_create_author(self):
        reader = CSVDataReader("test.csv")

        author1 = reader.get_or_create_author(1, "Alice")
        author2 = reader.get_or_create_author(1, "Alice")
        author3 = reader.get_or_create_author(2, "Bob")

        assert author1 is author2
        assert author1 is not author3
        assert author1.id == 1
        assert author1.name == "Alice"
        assert author3.id == 2
        assert author3.name == "Bob"

    def test_get_or_create_category(self):
        reader = CSVDataReader("test.csv")

        category1 = reader.get_or_create_category("Desserts")
        category2 = reader.get_or_create_category("Desserts")
        category3 = reader.get_or_create_category("Main Course")

        assert category1 is category2
        assert category1 is not category3
        assert category1.name == "Desserts"
        assert category3.name == "Main Course"

    def test_create_nutrition(self):
        reader = CSVDataReader("test.csv")
        row = {
            "Calories": "300.0",
            "FatContent": "10.0",
            "SaturatedFatContent": "5.0",
            "CarbohydrateContent": "50.0",
            "FiberContent": "200.0",
            "SugarContent": "30.0",
            "ProteinContent": "5.0",
            "SodiumContent": "20.0",
            "CholesterolContent": "8.0"
        }

        nutrition = reader.create_nutrition(1, row)

        assert nutrition.id == 1
        assert nutrition.calories == 300.0
        assert nutrition.fat == 10.0
        assert nutrition.saturated_fat == 5.0
        assert nutrition.carbohydrates == 50.0
        assert nutrition.fiber == 200.0
        assert nutrition.sugar == 30.0
        assert nutrition.protein == 5.0
        assert nutrition.sodium == 20.0
        assert nutrition.cholesterol == 8.0

    def test_create_recipe_from_row(self, sample_csv_data):
        reader = CSVDataReader("test.csv")
        recipe = reader.create_recipe_from_row(sample_csv_data[0])

        assert recipe.id == 1
        assert recipe.name == "Apple Pie"
        assert recipe.author.id == 101
        assert recipe.author.name == "Alice Smith"
        assert recipe.cook_time == 60
        assert recipe.preparation_time == 30
        assert recipe.description == "Delicious homemade apple pie"
        assert recipe.category.name == "Desserts"
        assert recipe.ingredients == ["flour", "sugar"]
        assert recipe.instructions == ["Mix ingredients", "Bake at 350F"]
        assert recipe.servings == "8"
        assert recipe.recipe_yield == "1 pie"
        assert recipe.nutrition is not None

    def test_create_recipe_from_row_invalid_data(self):
        reader = CSVDataReader("test.csv")
        invalid_row = {
            "RecipeId": "invalid",
            "Name": "",
            "AuthorId": "invalid",
            "AuthorName": ""
        }

        with pytest.raises(ValueError):
            reader.create_recipe_from_row(invalid_row)

    def test_read_all_recipes(self, temp_csv_file, sample_csv_data):
        reader = CSVDataReader(temp_csv_file)
        recipes = reader.read_all_recipes()

        assert len(recipes) == 2
        assert recipes[0].name == "Apple Pie"
        assert recipes[1].name == "Chicken Curry"

        authors = set(recipe.author.name for recipe in recipes)
        assert len(authors) == 2
        assert "Alice Smith" in authors
        assert "Bob Johnson" in authors

        categories = set(recipe.category.name for recipe in recipes if recipe.category)
        assert len(categories) >= 1
        assert "Desserts" in categories
        assert "Main Course" in categories

        os.unlink(temp_csv_file)

    def test_error_handling_invalid_recipe_id(self, temp_csv_file):
        with open(temp_csv_file, 'w', newline='', encoding='utf-8') as f:
            writer = csv.writer(f)
            writer.writerow(["RecipeId", "Name", "AuthorId", "AuthorName"])
            writer.writerow(["invalid", "Test Recipe", "1", "Test Author"])

        reader = CSVDataReader(temp_csv_file)

        # read_all_recipes catches ValueError and continues, so it should return empty list
        recipes = reader.read_all_recipes()
        assert len(recipes) == 0

        os.unlink(temp_csv_file)