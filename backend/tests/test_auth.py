"""Authentication routes tests."""

import pytest
from httpx import ASGITransport, AsyncClient
from jose import jwt
from sqlalchemy import select
from sqlalchemy.ext.asyncio import AsyncSession

from app.config import settings
from app.main import app
from app.models import User
from app.routes.auth import (
    create_access_token,
    get_password_hash,
    verify_password,
)


class TestPasswordHashing:
    """Tests for password hashing functions."""

    def test_get_password_hash(self):
        """Test password hashing."""
        password = "testpassword123"
        hashed = get_password_hash(password)
        assert hashed != password
        assert hashed.startswith("$2b$")

    def test_verify_password_correct(self):
        """Test password verification with correct password."""
        password = "testpassword123"
        hashed = get_password_hash(password)
        assert verify_password(password, hashed) is True

    def test_verify_password_incorrect(self):
        """Test password verification with incorrect password."""
        password = "testpassword123"
        hashed = get_password_hash(password)
        assert verify_password("wrongpassword", hashed) is False


class TestJWTToken:
    """Tests for JWT token functions."""

    def test_create_access_token(self):
        """Test JWT token creation."""
        data = {"sub": "test-user-id"}
        token = create_access_token(data)
        assert token is not None
        assert isinstance(token, str)

    def test_create_access_token_with_expiry(self):
        """Test JWT token creation with custom expiry."""
        from datetime import timedelta

        data = {"sub": "test-user-id"}
        token = create_access_token(data, expires_delta=timedelta(minutes=30))
        payload = jwt.decode(
            token, settings.JWT_SECRET_KEY, algorithms=[settings.JWT_ALGORITHM]
        )
        assert payload["sub"] == "test-user-id"
        assert "exp" in payload


class TestRegisterEndpoint:
    """Tests for /register endpoint."""

    @pytest.mark.asyncio
    async def test_register_success(self, test_session: AsyncSession):
        """Test successful user registration."""
        async with AsyncClient(
            transport=ASGITransport(app=app), base_url="http://test"
        ) as client:
            # Override dependency
            app.dependency_overrides[lambda: None] = lambda: test_session

            response = await client.post(
                "/api/v1/auth/register",
                json={
                    "username": "newuser",
                    "email": "newuser@example.com",
                    "password": "password123",
                    "full_name": "New User",
                },
            )

            # Clean up
            app.dependency_overrides.clear()

        assert response.status_code == 201
        data = response.json()
        assert data["username"] == "newuser"
        assert data["email"] == "newuser@example.com"
        assert data["full_name"] == "New User"
        assert data["is_active"] is True
        assert "id" in data

    @pytest.mark.asyncio
    async def test_register_duplicate_username(self, test_session: AsyncSession):
        """Test registration with duplicate username."""
        # Create first user
        user = User(
            username="existinguser",
            email="existing@example.com",
            password_hash=get_password_hash("password123"),
        )
        test_session.add(user)
        await test_session.commit()

        async with AsyncClient(
            transport=ASGITransport(app=app), base_url="http://test"
        ) as client:
            app.dependency_overrides[lambda: None] = lambda: test_session

            response = await client.post(
                "/api/v1/auth/register",
                json={
                    "username": "existinguser",
                    "email": "different@example.com",
                    "password": "password123",
                },
            )

            app.dependency_overrides.clear()

        assert response.status_code == 400
        assert "Username already registered" in response.json()["detail"]

    @pytest.mark.asyncio
    async def test_register_duplicate_email(self, test_session: AsyncSession):
        """Test registration with duplicate email."""
        user = User(
            username="user1",
            email="same@example.com",
            password_hash=get_password_hash("password123"),
        )
        test_session.add(user)
        await test_session.commit()

        async with AsyncClient(
            transport=ASGITransport(app=app), base_url="http://test"
        ) as client:
            app.dependency_overrides[lambda: None] = lambda: test_session

            response = await client.post(
                "/api/v1/auth/register",
                json={
                    "username": "user2",
                    "email": "same@example.com",
                    "password": "password123",
                },
            )

            app.dependency_overrides.clear()

        assert response.status_code == 400
        assert "Email already registered" in response.json()["detail"]

    @pytest.mark.asyncio
    async def test_register_invalid_email(self, test_session: AsyncSession):
        """Test registration with invalid email format."""
        async with AsyncClient(
            transport=ASGITransport(app=app), base_url="http://test"
        ) as client:
            app.dependency_overrides[lambda: None] = lambda: test_session

            response = await client.post(
                "/api/v1/auth/register",
                json={
                    "username": "newuser",
                    "email": "invalid-email",
                    "password": "password123",
                },
            )

            app.dependency_overrides.clear()

        assert response.status_code == 422


class TestTokenEndpoint:
    """Tests for /token endpoint."""

    @pytest.mark.asyncio
    async def test_login_success(self, test_session: AsyncSession):
        """Test successful login."""
        user = User(
            username="loginuser",
            email="login@example.com",
            password_hash=get_password_hash("password123"),
            is_active=True,
        )
        test_session.add(user)
        await test_session.commit()

        async with AsyncClient(
            transport=ASGITransport(app=app), base_url="http://test"
        ) as client:
            app.dependency_overrides[lambda: None] = lambda: test_session

            response = await client.post(
                "/api/v1/auth/token",
                data={"username": "loginuser", "password": "password123"},
            )

            app.dependency_overrides.clear()

        assert response.status_code == 200
        data = response.json()
        assert "access_token" in data
        assert data["token_type"] == "bearer"

    @pytest.mark.asyncio
    async def test_login_wrong_password(self, test_session: AsyncSession):
        """Test login with wrong password."""
        user = User(
            username="loginuser",
            email="login@example.com",
            password_hash=get_password_hash("password123"),
        )
        test_session.add(user)
        await test_session.commit()

        async with AsyncClient(
            transport=ASGITransport(app=app), base_url="http://test"
        ) as client:
            app.dependency_overrides[lambda: None] = lambda: test_session

            response = await client.post(
                "/api/v1/auth/token",
                data={"username": "loginuser", "password": "wrongpassword"},
            )

            app.dependency_overrides.clear()

        assert response.status_code == 401
        assert "Incorrect username or password" in response.json()["detail"]

    @pytest.mark.asyncio
    async def test_login_nonexistent_user(self, test_session: AsyncSession):
        """Test login with non-existent user."""
        async with AsyncClient(
            transport=ASGITransport(app=app), base_url="http://test"
        ) as client:
            app.dependency_overrides[lambda: None] = lambda: test_session

            response = await client.post(
                "/api/v1/auth/token",
                data={"username": "nonexistent", "password": "password123"},
            )

            app.dependency_overrides.clear()

        assert response.status_code == 401


class TestMeEndpoint:
    """Tests for /me endpoint."""

    @pytest.mark.asyncio
    async def test_get_current_user_success(self, test_session: AsyncSession):
        """Test getting current user info."""
        user = User(
            username="meuser",
            email="me@example.com",
            password_hash=get_password_hash("password123"),
            full_name="Me User",
            is_active=True,
        )
        test_session.add(user)
        await test_session.commit()
        await test_session.refresh(user)

        token = create_access_token(data={"sub": str(user.id)})

        async with AsyncClient(
            transport=ASGITransport(app=app), base_url="http://test"
        ) as client:
            app.dependency_overrides[lambda: None] = lambda: test_session

            response = await client.get(
                "/api/v1/auth/me",
                headers={"Authorization": f"Bearer {token}"},
            )

            app.dependency_overrides.clear()

        assert response.status_code == 200
        data = response.json()
        assert data["username"] == "meuser"
        assert data["email"] == "me@example.com"
        assert data["full_name"] == "Me User"

    @pytest.mark.asyncio
    async def test_get_current_user_no_token(self, test_session: AsyncSession):
        """Test getting current user without token."""
        async with AsyncClient(
            transport=ASGITransport(app=app), base_url="http://test"
        ) as client:
            app.dependency_overrides[lambda: None] = lambda: test_session

            response = await client.get("/api/v1/auth/me")

            app.dependency_overrides.clear()

        assert response.status_code == 401

    @pytest.mark.asyncio
    async def test_get_current_user_invalid_token(self, test_session: AsyncSession):
        """Test getting current user with invalid token."""
        async with AsyncClient(
            transport=ASGITransport(app=app), base_url="http://test"
        ) as client:
            app.dependency_overrides[lambda: None] = lambda: test_session

            response = await client.get(
                "/api/v1/auth/me",
                headers={"Authorization": "Bearer invalid_token"},
            )

            app.dependency_overrides.clear()

        assert response.status_code == 401

    @pytest.mark.asyncio
    async def test_get_current_user_inactive_user(self, test_session: AsyncSession):
        """Test getting current user when user is inactive."""
        user = User(
            username="inactiveuser",
            email="inactive@example.com",
            password_hash=get_password_hash("password123"),
            is_active=False,
        )
        test_session.add(user)
        await test_session.commit()
        await test_session.refresh(user)

        token = create_access_token(data={"sub": str(user.id)})

        async with AsyncClient(
            transport=ASGITransport(app=app), base_url="http://test"
        ) as client:
            app.dependency_overrides[lambda: None] = lambda: test_session

            response = await client.get(
                "/api/v1/auth/me",
                headers={"Authorization": f"Bearer {token}"},
            )

            app.dependency_overrides.clear()

        assert response.status_code == 400
        assert "Inactive user" in response.json()["detail"]


class TestLogoutEndpoint:
    """Tests for /logout endpoint."""

    @pytest.mark.asyncio
    async def test_logout_success(self, test_session: AsyncSession):
        """Test successful logout."""
        user = User(
            username="logoutuser",
            email="logout@example.com",
            password_hash=get_password_hash("password123"),
            is_active=True,
        )
        test_session.add(user)
        await test_session.commit()
        await test_session.refresh(user)

        token = create_access_token(data={"sub": str(user.id)})

        async with AsyncClient(
            transport=ASGITransport(app=app), base_url="http://test"
        ) as client:
            app.dependency_overrides[lambda: None] = lambda: test_session

            response = await client.post(
                "/api/v1/auth/logout",
                headers={"Authorization": f"Bearer {token}"},
            )

            app.dependency_overrides.clear()

        assert response.status_code == 200
        assert "Successfully logged out" in response.json()["message"]


class TestUserModel:
    """Tests for User model."""

    @pytest.mark.asyncio
    async def test_user_creation(self, test_session: AsyncSession):
        """Test user model creation."""
        user = User(
            username="modeluser",
            email="model@example.com",
            password_hash=get_password_hash("password123"),
            full_name="Model User",
        )
        test_session.add(user)
        await test_session.commit()
        await test_session.refresh(user)

        assert user.id is not None
        assert user.username == "modeluser"
        assert user.email == "model@example.com"
        assert user.full_name == "Model User"
        assert user.is_active is True
        assert user.is_superuser is False
        assert user.created_at is not None

    @pytest.mark.asyncio
    async def test_user_unique_username(self, test_session: AsyncSession):
        """Test username uniqueness constraint."""
        user1 = User(
            username="uniqueuser",
            email="unique1@example.com",
            password_hash="hash1",
        )
        test_session.add(user1)
        await test_session.commit()

        user2 = User(
            username="uniqueuser",
            email="unique2@example.com",
            password_hash="hash2",
        )
        test_session.add(user2)

        with pytest.raises(Exception):  # IntegrityError
            await test_session.commit()