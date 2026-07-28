from abc import ABC, abstractmethod
from typing import List, Optional
from recipe.domainmodel.recipe import Recipe
from recipe.domainmodel.category import Category
from recipe.domainmodel.author import Author
from recipe.domainmodel.user import User
from recipe.domainmodel.review import Review


class AbstractRepository(ABC):
    @abstractmethod
    def list_recipes(self) -> List[Recipe]:
        pass

    @abstractmethod
    def get_recipe(self, recipe_id: int) -> Optional[Recipe]:
        pass

    @abstractmethod
    def list_categories(self) -> List[Category]:
        pass

    @abstractmethod
    def get_category(self, category_name: str) -> Optional[Category]:
        pass

    @abstractmethod
    def list_authors(self) -> List[Author]:
        pass

    @abstractmethod
    def get_author(self, author_id: int) -> Optional[Author]:
        pass

    @abstractmethod
    def add_recipe(self, recipe: Recipe) -> None:
        pass

    @abstractmethod
    def add_category(self, category: Category) -> None:
        pass

    @abstractmethod
    def add_author(self, author: Author) -> None:
        pass

    @abstractmethod
    def list_users(self) -> List[User]:
        pass

    @abstractmethod
    def get_user(self, user_id: int) -> Optional[User]:
        pass

    @abstractmethod
    def get_user_by_username(self, username: str) -> Optional[User]:
        pass

    @abstractmethod
    def get_user_by_email(self, email: str) -> Optional[User]:
        pass

    @abstractmethod
    def add_user(self, user: User) -> None:
        pass

    @abstractmethod
    def get_next_user_id(self) -> int:
        pass

    @abstractmethod
    def list_reviews(self) -> List[Review]:
        pass

    @abstractmethod
    def get_review(self, review_id: int) -> Optional[Review]:
        pass

    @abstractmethod
    def add_review(self, review: Review) -> None:
        pass

    @abstractmethod
    def remove_review(self, review: Review) -> None:
        pass

    @abstractmethod
    def get_next_review_id(self) -> int:
        pass

    @abstractmethod
    def list_favourites(self) -> List['Favourite']:
        pass

    @abstractmethod
    def get_favourite(self, favourite_id: int) -> Optional['Favourite']:
        pass

    @abstractmethod
    def get_user_favourites(self, user: 'User') -> List['Favourite']:
        pass

    @abstractmethod
    def is_recipe_favourited_by_user(self, user: 'User', recipe: 'Recipe') -> bool:
        pass

    @abstractmethod
    def add_favourite(self, favourite: 'Favourite') -> None:
        pass

    @abstractmethod
    def remove_favourite(self, favourite: 'Favourite') -> None:
        pass

    @abstractmethod
    def remove_favourite_by_user_and_recipe(self, user: 'User', recipe: 'Recipe') -> None:
        pass

    @abstractmethod
    def get_next_favourite_id(self) -> int:
        pass

    @abstractmethod
    def get_recipe_reviews(self, recipe: 'Recipe') -> List[Review]:
        pass