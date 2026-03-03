"""Test configuration and fixtures."""

import asyncio
from collections.abc import AsyncGenerator, Generator
from typing import Any
from unittest.mock import AsyncMock, MagicMock, patch
from uuid import uuid4

import pytest
from httpx import ASGITransport, AsyncClient
from sqlalchemy.ext.asyncio import AsyncSession, async_sessionmaker, create_async_engine
from sqlmodel import SQLModel

# Use in-memory SQLite for testing
TEST_DATABASE_URL = "sqlite+aiosqlite:///:memory:"


@pytest.fixture(scope="session")
def event_loop() -> Generator[asyncio.AbstractEventLoop, None, None]:
    """Create event loop for async tests."""
    loop = asyncio.new_event_loop()
    yield loop
    loop.close()


@pytest.fixture
async def test_engine():
    """Create test database engine."""
    engine = create_async_engine(
        TEST_DATABASE_URL,
        echo=False,
        future=True,
    )
    async with engine.begin() as conn:
        await conn.run_sync(SQLModel.metadata.create_all)
    yield engine
    async with engine.begin() as conn:
        await conn.run_sync(SQLModel.metadata.drop_all)


@pytest.fixture
async def test_session(test_engine) -> AsyncGenerator[AsyncSession, None]:
    """Create test database session."""
    session_maker = async_sessionmaker(
        test_engine,
        class_=AsyncSession,
        expire_on_commit=False,
    )
    async with session_maker() as session:
        yield session


@pytest.fixture
def mock_settings():
    """Mock application settings."""
    with patch("app.config.settings") as mock:
        mock.APP_NAME = "Agent Platform Test"
        mock.APP_VERSION = "0.1.0"
        mock.DEBUG = True
        mock.DATABASE_URL = TEST_DATABASE_URL
        mock.REDIS_URL = "redis://localhost:6379/1"
        mock.JWT_SECRET_KEY = "test-secret-key-for-testing-only"
        mock.JWT_ALGORITHM = "HS256"
        mock.JWT_EXPIRE_MINUTES = 60
        mock.API_V1_PREFIX = "/api/v1"
        yield mock


@pytest.fixture
def mock_redis():
    """Mock Redis client."""
    redis_mock = MagicMock()
    redis_mock.get = AsyncMock(return_value=None)
    redis_mock.set = AsyncMock(return_value=True)
    redis_mock.delete = AsyncMock(return_value=1)
    redis_mock.exists = AsyncMock(return_value=0)
    with patch("redis.asyncio.from_url", return_value=redis_mock):
        yield redis_mock


@pytest.fixture
def sample_user_data() -> dict[str, Any]:
    """Sample user data for testing."""
    return {
        "id": uuid4(),
        "username": "testuser",
        "email": "test@example.com",
        "password_hash": "$2b$12$testhashedpassword",
        "full_name": "Test User",
        "is_active": True,
        "is_superuser": False,
    }


@pytest.fixture
def sample_agent_data() -> dict[str, Any]:
    """Sample agent data for testing."""
    return {
        "id": uuid4(),
        "name": "test-agent",
        "display_name": "Test Agent",
        "description": "A test agent",
        "system_prompt": "You are a test agent.",
        "permission_mode": "interactive",
        "max_turns": 50,
        "tools": ["read", "write", "bash"],
        "skills": [],
        "mcp_servers": [],
        "config": {},
        "is_template": False,
        "is_active": True,
    }


@pytest.fixture
def sample_session_data() -> dict[str, Any]:
    """Sample session data for testing."""
    return {
        "id": uuid4(),
        "title": "Test Session",
        "worktree_path": "/tmp/worktrees/test",
        "initial_prompt": "Hello, test!",
        "status": "active",
        "messages": [],
        "metadata": {},
    }


@pytest.fixture
def sample_provider_data() -> dict[str, Any]:
    """Sample model provider data for testing."""
    return {
        "id": uuid4(),
        "name": "anthropic",
        "display_name": "Anthropic",
        "api_key_encrypted": None,
        "base_url": "https://api.anthropic.com",
        "config": {},
        "is_active": True,
    }


@pytest.fixture
def sample_model_data() -> dict[str, Any]:
    """Sample model data for testing."""
    return {
        "id": uuid4(),
        "name": "claude-sonnet-4-6",
        "display_name": "Claude Sonnet 4.6",
        "model_type": "chat",
        "max_tokens": 4096,
        "supports_vision": True,
        "supports_tools": True,
        "pricing_input": 3.0,
        "pricing_output": 15.0,
        "config": {},
        "is_active": True,
    }


@pytest.fixture
def sample_skill_data() -> dict[str, Any]:
    """Sample skill data for testing."""
    return {
        "id": uuid4(),
        "name": "testing",
        "display_name": "Testing",
        "description": "Testing skill",
        "category": "development",
        "tools": ["pytest", "coverage"],
        "workflows": [],
        "references": [],
        "hooks": {},
        "config": {},
        "is_builtin": False,
        "is_active": True,
    }


@pytest.fixture
def sample_mcp_server_data() -> dict[str, Any]:
    """Sample MCP server data for testing."""
    return {
        "id": uuid4(),
        "name": "filesystem",
        "display_name": "Filesystem",
        "description": "Filesystem MCP server",
        "transport": "stdio",
        "command": "mcp-filesystem",
        "url": None,
        "env": {},
        "config": {},
        "is_builtin": True,
        "is_active": True,
    }