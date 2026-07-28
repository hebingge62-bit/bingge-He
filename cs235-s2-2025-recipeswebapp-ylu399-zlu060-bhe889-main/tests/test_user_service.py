import pytest
from unittest.mock import Mock
from recipe.services.user_service import UserService
from recipe.domainmodel.user import User


class TestUserService:

    @pytest.fixture
    def mock_repository(self):
        repo = Mock()
        repo.get_user_by_username.return_value = None
        repo.get_user_by_email.return_value = None
        repo.get_next_user_id.return_value = 1
        return repo

    @pytest.fixture
    def user_service(self, mock_repository):
        return UserService(mock_repository)

    def test_create_user_success(self, user_service, mock_repository):
        """Test successful user creation"""
        user = user_service.create_user("testuser", "test@example.com", "password123")

        assert isinstance(user, User)
        assert user.username == "testuser"
        assert user.email == "test@example.com"
        assert user.check_password("password123")
        mock_repository.add_user.assert_called_once_with(user)

    def test_create_user_username_exists(self, user_service, mock_repository):
        """Test exception when username exists"""
        existing_user = User(1, "testuser", "existing@example.com")
        mock_repository.get_user_by_username.return_value = existing_user

        with pytest.raises(ValueError, match="Username already exists"):
            user_service.create_user("testuser", "test@example.com", "password123")

    def test_create_user_email_exists(self, user_service, mock_repository):
        """Test exception when email exists"""
        existing_user = User(1, "existing", "test@example.com")
        mock_repository.get_user_by_email.return_value = existing_user

        with pytest.raises(ValueError, match="Email already registered"):
            user_service.create_user("testuser", "test@example.com", "password123")

    def test_create_user_short_password(self, user_service, mock_repository):
        """Test exception when password too short"""
        with pytest.raises(ValueError, match="Password must be at least 6 characters long"):
            user_service.create_user("testuser", "test@example.com", "123")

    def test_authenticate_user_success(self, user_service, mock_repository):
        """Test successful user authentication"""
        user = User(1, "testuser", "test@example.com")
        user.set_password("password123")
        mock_repository.get_user_by_username.return_value = user

        result = user_service.authenticate_user("testuser", "password123")
        assert result == user

    def test_authenticate_user_wrong_password(self, user_service, mock_repository):
        """Test returning None for wrong password"""
        user = User(1, "testuser", "test@example.com")
        user.set_password("password123")
        mock_repository.get_user_by_username.return_value = user

        result = user_service.authenticate_user("testuser", "wrongpassword")
        assert result is None

    def test_authenticate_user_not_found(self, user_service, mock_repository):
        """Test returning None when user not found"""
        mock_repository.get_user_by_username.return_value = None

        result = user_service.authenticate_user("nonexistent", "password123")
        assert result is None

    def test_get_user_by_id(self, user_service, mock_repository):
        """Test getting user by ID"""
        user = User(1, "testuser", "test@example.com")
        mock_repository.get_user.return_value = user

        result = user_service.get_user_by_id(1)
        assert result == user
        mock_repository.get_user.assert_called_once_with(1)

    def test_get_user_by_username(self, user_service, mock_repository):
        """Test getting user by username"""
        user = User(1, "testuser", "test@example.com")
        mock_repository.get_user_by_username.return_value = user

        result = user_service.get_user_by_username("testuser")
        assert result == user
        mock_repository.get_user_by_username.assert_called_once_with("testuser")

    def test_get_user_by_email(self, user_service, mock_repository):
        """Test getting user by email"""
        user = User(1, "testuser", "test@example.com")
        mock_repository.get_user_by_email.return_value = user

        result = user_service.get_user_by_email("test@example.com")
        assert result == user
        mock_repository.get_user_by_email.assert_called_once_with("test@example.com")