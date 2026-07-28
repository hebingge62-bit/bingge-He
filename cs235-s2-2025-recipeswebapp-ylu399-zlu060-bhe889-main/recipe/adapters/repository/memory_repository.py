from typing import List, Optional, Dict
from recipe.adapters.repository.abstract_repository import AbstractRepository
from recipe.domainmodel.recipe import Recipe
from recipe.domainmodel.category import Category
from recipe.domainmodel.author import Author
from recipe.domainmodel.user import User
from recipe.domainmodel.review import Review
from recipe.domainmodel.favourite import Favourite
from recipe.adapters.datareader.csvdatareader import CSVDataReader


class MemoryRepository(AbstractRepository):
    def __init__(self):
        self._recipes: Dict[int, Recipe] = {}
        self._categories: Dict[str, Category] = {}
        self._authors: Dict[int, Author] = {}
        self._users: Dict[int, User] = {}
        self._users_by_username: Dict[str, User] = {}
        self._users_by_email: Dict[str, User] = {}
        self._next_user_id = 1
        self._reviews: Dict[int, Review] = {}
        self._next_review_id = 1
        self._favourites: Dict[int, Favourite] = {}
        self._next_favourite_id = 1

    def load_data(self, csv_reader: CSVDataReader) -> None:
        recipes = csv_reader.read_all_recipes()
        for recipe in recipes:
            self.add_recipe(recipe)
            if recipe.author:
                self.add_author(recipe.author)
            if recipe.category:
                self.add_category(recipe.category)

    def list_recipes(self) -> List[Recipe]:
        return list(self._recipes.values())

    def get_recipe(self, recipe_id: int) -> Optional[Recipe]:
        return self._recipes.get(recipe_id)

    def list_categories(self) -> List[Category]:
        return list(self._categories.values())

    def get_category(self, category_name: str) -> Optional[Category]:
        return self._categories.get(category_name)

    def list_authors(self) -> List[Author]:
        return list(self._authors.values())

    def get_author(self, author_id: int) -> Optional[Author]:
        return self._authors.get(author_id)

    def add_recipe(self, recipe: Recipe) -> None:
        self._recipes[recipe.id] = recipe

    def add_category(self, category: Category) -> None:
        self._categories[category.name] = category

    def add_author(self, author: Author) -> None:
        self._authors[author.id] = author

    def list_users(self) -> List[User]:
        return list(self._users.values())

    def get_user(self, user_id: int) -> Optional[User]:
        return self._users.get(user_id)

    def get_user_by_username(self, username: str) -> Optional[User]:
        return self._users_by_username.get(username)

    def get_user_by_email(self, email: str) -> Optional[User]:
        return self._users_by_email.get(email)

    def add_user(self, user: User) -> None:
        self._users[user.user_id] = user
        self._users_by_username[user.username] = user
        self._users_by_email[user.email] = user

    def get_next_user_id(self) -> int:
        user_id = self._next_user_id
        self._next_user_id += 1
        return user_id

    def list_reviews(self) -> List[Review]:
        return list(self._reviews.values())

    def get_review(self, review_id: int) -> Optional[Review]:
        return self._reviews.get(review_id)

    def add_review(self, review: Review) -> None:
        self._reviews[review.id] = review

    def remove_review(self, review: Review) -> None:
        if review.id in self._reviews:
            del self._reviews[review.id]

    def get_next_review_id(self) -> int:
        review_id = self._next_review_id
        self._next_review_id += 1
        return review_id

    def list_favourites(self) -> List[Favourite]:
        return list(self._favourites.values())

    def get_favourite(self, favourite_id: int) -> Optional[Favourite]:
        return self._favourites.get(favourite_id)

    def get_user_favourites(self, user: User) -> List[Favourite]:
        return [f for f in self._favourites.values() if f.user == user]

    def get_recipe_reviews(self, recipe: Recipe) -> List[Review]:
        return [review for review in self._reviews.values() if review.recipe == recipe]

    def is_recipe_favourited_by_user(self, user: User, recipe: Recipe) -> bool:
        for favourite in self._favourites.values():
            if favourite.user == user and favourite.recipe == recipe:
                return True
        return False

    def add_favourite(self, favourite: Favourite) -> None:
        self._favourites[favourite.id] = favourite

    def remove_favourite(self, favourite: Favourite) -> None:
        if favourite.id in self._favourites:
            del self._favourites[favourite.id]

    def remove_favourite_by_user_and_recipe(self, user: User, recipe: Recipe) -> None:
        for favourite_id, favourite in list(self._favourites.items()):
            if favourite.user == user and favourite.recipe == recipe:
                del self._favourites[favourite_id]
                break

    def get_next_favourite_id(self) -> int:
        favourite_id = self._next_favourite_id
        self._next_favourite_id += 1
        return favourite_id