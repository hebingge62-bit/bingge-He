from __future__ import annotations
from typing import TYPE_CHECKING
import hashlib
import secrets

if TYPE_CHECKING:
    from recipe.domainmodel.recipe import Recipe
    from recipe.domainmodel.review import Review

class User:
    def __init__(self, user_id: int, username: str, email: str, password_hash: str = None):
        if not isinstance(user_id, int) or user_id <= 0:
            raise ValueError("user_id must be a positive integer")
        if not isinstance(username, str) or not username.strip():
            raise ValueError("username must be a non-empty string")
        if not isinstance(email, str) or not email.strip():
            raise ValueError("email must be a non-empty string")

        self.__user_id = user_id
        self.__username = username.strip()
        self.__email = email.strip()
        self.__password_hash = password_hash
        self.__favorites: list[Recipe] = []
        self.__reviews: list[Review] = []

    @property
    def user_id(self) -> int:
        return self.__user_id

    @property
    def username(self) -> str:
        return self.__username

    @property
    def email(self) -> str:
        return self.__email

    @property
    def password_hash(self) -> str:
        return self.__password_hash

    @property
    def favorites(self) -> list[Recipe]:
        return self.__favorites.copy()

    @property
    def reviews(self) -> list[Review]:
        return self.__reviews.copy()

    def set_password(self, password: str) -> None:
        """Set password"""
        if not isinstance(password, str) or len(password) < 6:
            raise ValueError("Password must be at least 6 characters long")

        salt = secrets.token_hex(16)
        password_hash = hashlib.pbkdf2_hmac('sha256', password.encode('utf-8'), salt.encode('utf-8'), 100000)
        self.__password_hash = f"{salt}:{password_hash.hex()}"

    def check_password(self, password: str) -> bool:
        """Verify password"""
        if not self.__password_hash:
            return False

        try:
            salt, stored_hash = self.__password_hash.split(':')
            password_hash = hashlib.pbkdf2_hmac('sha256', password.encode('utf-8'), salt.encode('utf-8'), 100000)
            return password_hash.hex() == stored_hash
        except ValueError:
            return False

    def add_favorite(self, recipe: Recipe) -> None:
        """Add favorite"""
        if recipe not in self.__favorites:
            self.__favorites.append(recipe)

    def remove_favorite(self, recipe: Recipe) -> None:
        """Remove favorite"""
        if recipe in self.__favorites:
            self.__favorites.remove(recipe)

    def is_favorite(self, recipe: Recipe) -> bool:
        """Check if favorited"""
        return recipe in self.__favorites

    def add_review(self, review: Review) -> None:
        """Add review"""
        if review not in self.__reviews:
            self.__reviews.append(review)

    def remove_review(self, review: Review) -> None:
        """Remove review"""
        if review in self.__reviews:
            self.__reviews.remove(review)

    def __repr__(self) -> str:
        return f"<User {self.__username} (ID: {self.__user_id})>"

    def __eq__(self, other) -> bool:
        if not isinstance(other, User):
            return False
        return self.__user_id == other.__user_id

    def __lt__(self, other) -> bool:
        if not isinstance(other, User):
            raise TypeError("Comparison must be between User instances")
        return self.__user_id < other.__user_id

    def __hash__(self) -> int:
        return hash(self.__user_id)

    # Flask-Login compatibility
    @property
    def is_active(self) -> bool:
        return True

    @property
    def is_authenticated(self) -> bool:
        return True

    @property
    def is_anonymous(self) -> bool:
        return False

    def get_id(self) -> str:
        return str(self.__user_id)