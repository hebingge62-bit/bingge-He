from dataclasses import dataclass
from datetime import datetime
from typing import TYPE_CHECKING

if TYPE_CHECKING:
    from .user import User
    from .recipe import Recipe
@dataclass(eq=False)
class Review:
    def __init__(self, review_id: int, user: "User", recipe: "Recipe", rating: float,
                 comment: str, created_at: datetime = None):
        if not isinstance(review_id, int) or review_id <= 0:
            raise ValueError("review_id must be a positive int.")
        if user is None:
            raise ValueError("user is required.")
        if not isinstance(rating, (int, float)) or rating < 0 or rating > 5:
            raise ValueError("rating must be a number between 0 and 5.")

        self.__id = review_id
        self.__user = user
        self.__recipe = recipe
        self.__rating = float(rating)
        self.__comment = comment
        self.__created_at = created_at if created_at is not None else datetime.now()

    def __repr__(self) -> str:
        return f"<Review {self.id}: rating={self.rating}>"

    def __eq__(self, other) -> bool:
        if not isinstance(other, Review):
            return False
        return self.id == other.id

    def __lt__(self, other) -> bool:
        if not isinstance(other, Review):
            raise TypeError("Comparison must be between Review instances")
        return self.id < other.id

    def __hash__(self) -> int:
        return hash(self.id)

    @property
    def id(self) -> int:
        return self.__id

    @property
    def user(self) -> "User":
        return self.__user

    @property
    def recipe(self) -> "Recipe":
        return self.__recipe

    @recipe.setter
    def recipe(self, value: "Recipe"):
        self.__recipe = value

    @property
    def rating(self) -> float:
        return self.__rating

    @property
    def comment(self) -> str:
        return self.__comment

    @property
    def created_at(self) -> datetime:
        return self.__created_at