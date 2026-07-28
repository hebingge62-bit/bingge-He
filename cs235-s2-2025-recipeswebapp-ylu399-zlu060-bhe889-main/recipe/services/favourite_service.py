"""favourite_service"""
from typing import List
from recipe.adapters.repository.abstract_repository import AbstractRepository
from recipe.domainmodel.favourite import Favourite
from recipe.domainmodel.user import User
from recipe.domainmodel.recipe import Recipe


class FavouriteService:

    def __init__(self, repository: AbstractRepository):
        self.repository = repository

    def add_favourite(self, user: User, recipe: Recipe) -> Favourite:
        if not user or not recipe:
            raise ValueError("User and recipe are required")

        # check if in favourite
        if self.repository.is_recipe_favourited_by_user(user, recipe):
            raise ValueError("Already in favourite")

        favourite_id = self.repository.get_next_favourite_id()
        favourite = Favourite(favourite_id, user, recipe)

        self.repository.add_favourite(favourite)
        return favourite

    def remove_favourite(self, user: User, recipe: Recipe) -> None:
        if not user or not recipe:
            raise ValueError("User and recipe are required")

        # check if in favourite
        if not self.repository.is_recipe_favourited_by_user(user, recipe):
            raise ValueError("Recipe not in favourite")

        self.repository.remove_favourite_by_user_and_recipe(user, recipe)

    def toggle_favourite(self, user: User, recipe: Recipe) -> bool:
        if not user or not recipe:
            raise ValueError("User and recipe are required")

        if self.repository.is_recipe_favourited_by_user(user, recipe):
            self.remove_favourite(user, recipe)
            return False  # removed
        else:
            self.add_favourite(user, recipe)
            return True  # added

    def get_user_favourites(self, user: User) -> List[Favourite]:
        if not user:
            raise ValueError("User is required")

        return self.repository.get_user_favourites(user)

    def is_favourited(self, user: User, recipe: Recipe) -> bool:
        if not user or not recipe:
            return False

        return self.repository.is_recipe_favourited_by_user(user, recipe)

    def get_favourite_count(self, recipe: Recipe) -> int:
        if not recipe:
            return 0

        all_favourites = self.repository.list_favourites()
        return len([f for f in all_favourites if f.recipe == recipe])