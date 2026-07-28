import csv
import ast
from pathlib import Path
from typing import List, Dict, Any, Optional
from datetime import datetime
from recipe.domainmodel.recipe import Recipe
from recipe.domainmodel.author import Author
from recipe.domainmodel.category import Category
from recipe.domainmodel.nutrition import Nutrition


class CSVDataReader:
    def __init__(self, csv_path: str):
        self.csv_path = Path(csv_path)
        self._authors_cache: Dict[int, Author] = {}
        self._categories_cache: Dict[str, Category] = {}

    def read_csv_file(self) -> List[Dict[str, Any]]:
        if not self.csv_path.exists():
            raise FileNotFoundError(f"CSV file not found: {self.csv_path}")

        data = []
        with open(self.csv_path, 'r', encoding='utf-8') as file:
            reader = csv.DictReader(file)
            for row in reader:
                data.append(row)
        return data

    def parse_int(self, value: str) -> int:
        try:
            return int(value)
        except (ValueError, TypeError):
            return 0

    def parse_float(self, value: str) -> float:
        try:
            return float(value)
        except (ValueError, TypeError):
            return 0.0

    def parse_date(self, date_str: str) -> Optional[datetime]:
        try:
            return datetime.strptime(date_str, '%Y-%m-%d')
        except (ValueError, TypeError):
            return None

    def parse_list_string(self, list_str: str) -> List[str]:
        try:
            if list_str and list_str.strip():
                return ast.literal_eval(list_str)
            return []
        except (ValueError, SyntaxError):
            return []

    def get_or_create_author(self, author_id: int, author_name: str) -> Author:
        if author_id not in self._authors_cache:
            self._authors_cache[author_id] = Author(author_id, author_name)
        return self._authors_cache[author_id]

    def get_or_create_category(self, category_name: str) -> Category:
        if category_name not in self._categories_cache:
            self._categories_cache[category_name] = Category(category_name)
        return self._categories_cache[category_name]

    def create_nutrition(self, recipe_id: int, row: Dict[str, Any]) -> Nutrition:
        return Nutrition(
            nutrition_id=recipe_id,
            calories=self.parse_float(row.get('Calories', '0')),
            fat=self.parse_float(row.get('FatContent', '0')),
            saturated_fat=self.parse_float(row.get('SaturatedFatContent', '0')),
            carbohydrates=self.parse_float(row.get('CarbohydrateContent', '0')),
            fiber=self.parse_float(row.get('FiberContent', '0')),
            sugar=self.parse_float(row.get('SugarContent', '0')),
            protein=self.parse_float(row.get('ProteinContent', '0')),
            sodium=self.parse_float(row.get('SodiumContent', '0')),
            cholesterol=self.parse_float(row.get('CholesterolContent', '0'))
        )

    def create_recipe_from_row(self, row: Dict[str, Any]) -> Recipe:
        recipe_id = self.parse_int(row.get('RecipeId', '0'))
        if recipe_id <= 0:
            raise ValueError("Invalid recipe ID")

        name = row.get('Name', '').strip()
        if not name:
            raise ValueError("Recipe name cannot be empty")

        author_id = self.parse_int(row.get('AuthorId', '0'))
        author_name = row.get('AuthorName', '').strip()
        if author_id <= 0 or not author_name:
            raise ValueError("Invalid author information")

        author = self.get_or_create_author(author_id, author_name)

        cook_time = self.parse_int(row.get('CookTime', '0'))
        preparation_time = self.parse_int(row.get('PrepTime', '0'))

        date_published = self.parse_date(row.get('DatePublished', ''))
        description = row.get('Description', '').strip()

        images = self.parse_list_string(row.get('Images', '[]'))

        category = None
        category_name = row.get('RecipeCategory', '').strip()
        if category_name:
            category = self.get_or_create_category(category_name)

        ingredient_quantities = self.parse_list_string(row.get('RecipeIngredientQuantities', '[]'))
        ingredients = self.parse_list_string(row.get('RecipeIngredientParts', '[]'))
        instructions = self.parse_list_string(row.get('RecipeInstructions', '[]'))

        servings = row.get('RecipeServings', '').strip()
        recipe_yield = row.get('RecipeYield', '').strip()

        nutrition = None
        if any(row.get(key) for key in ['Calories', 'FatContent', 'CarbohydrateContent', 'ProteinContent']):
            nutrition = self.create_nutrition(recipe_id, row)

        recipe = Recipe(
            recipe_id=recipe_id,
            name=name,
            author=author,
            cook_time=cook_time,
            preparation_time=preparation_time,
            created_date=date_published,
            description=description,
            images=images,
            category=category,
            ingredient_quantities=ingredient_quantities,
            ingredients=ingredients,
            rating=0.0,
            nutrition=nutrition,
            servings=servings,
            recipe_yield=recipe_yield,
            instructions=instructions
        )

        if category:
            category.add_recipe(recipe)

        return recipe

    def read_all_recipes(self) -> List[Recipe]:
        data = self.read_csv_file()
        recipes = []

        for row in data:
            try:
                recipe = self.create_recipe_from_row(row)
                recipes.append(recipe)
            except ValueError as e:
                print(f"Error creating recipe from row: {e}")
                continue

        return recipes