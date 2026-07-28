from typing import Optional
from recipe.adapters.repository.abstract_repository import AbstractRepository
from recipe.domainmodel.user import User


class UserService:
    def __init__(self, repository: AbstractRepository):
        self.repository = repository

    def create_user(self, username: str, email: str, password: str) -> User:
        """Create new user"""
        if self.repository.get_user_by_username(username):
            raise ValueError("Username already exists")

        if self.repository.get_user_by_email(email):
            raise ValueError("Email already registered")

        next_id = self.repository.get_next_user_id()

        user = User(next_id, username, email)
        user.set_password(password)

        self.repository.add_user(user)
        return user

    def authenticate_user(self, username: str, password: str) -> Optional[User]:
        """Authenticate user login"""
        user = self.repository.get_user_by_username(username)
        if user and user.check_password(password):
            return user
        return None

    def get_user_by_id(self, user_id: int) -> Optional[User]:
        """Get user by ID"""
        return self.repository.get_user(user_id)

    def get_user_by_username(self, username: str) -> Optional[User]:
        """Get user by username"""
        return self.repository.get_user_by_username(username)

    def get_user_by_email(self, email: str) -> Optional[User]:
        """Get user by email"""
        return self.repository.get_user_by_email(email)