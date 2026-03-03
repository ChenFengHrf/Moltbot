"""Database models for Agent Platform."""

import json
from datetime import datetime
from typing import Any, Optional
from uuid import UUID, uuid4

from sqlalchemy import Column, DateTime, ForeignKey, Numeric, Text, Boolean, Integer, String, Index
from sqlalchemy.dialects.postgresql import JSONB
from sqlalchemy.orm import relationship
from sqlmodel import Field, SQLModel


def generate_uuid() -> UUID:
    """Generate a new UUID."""
    return uuid4()


# ============================================
# User & Authentication
# ============================================

class User(SQLModel, table=True):
    """User model."""

    __tablename__ = "users"

    id: UUID = Field(default_factory=generate_uuid, primary_key=True)
    username: str = Field(max_length=50, unique=True, index=True)
    email: str = Field(max_length=255, unique=True, index=True)
    password_hash: str = Field(max_length=255)
    full_name: Optional[str] = Field(default=None, max_length=100)
    avatar_url: Optional[str] = Field(default=None, max_length=500)
    is_active: bool = Field(default=True)
    is_superuser: bool = Field(default=False)
    created_at: datetime = Field(default_factory=datetime.utcnow)
    updated_at: datetime = Field(default_factory=datetime.utcnow)


class Role(SQLModel, table=True):
    """Role model."""

    __tablename__ = "roles"

    id: UUID = Field(default_factory=generate_uuid, primary_key=True)
    name: str = Field(max_length=50, unique=True)
    description: Optional[str] = Field(default=None)
    permissions: list[str] = Field(default_factory=list, sa_column=Column(JSONB))
    created_at: datetime = Field(default_factory=datetime.utcnow)


class UserRole(SQLModel, table=True):
    """User-Role association."""

    __tablename__ = "user_roles"

    user_id: UUID = Field(foreign_key="users.id", primary_key=True)
    role_id: UUID = Field(foreign_key="roles.id", primary_key=True)


# ============================================
# Model Providers
# ============================================

class ModelProvider(SQLModel, table=True):
    """Model provider configuration."""

    __tablename__ = "model_providers"

    id: UUID = Field(default_factory=generate_uuid, primary_key=True)
    name: str = Field(max_length=100, unique=True)
    display_name: Optional[str] = Field(default=None, max_length=100)
    api_key_encrypted: Optional[str] = Field(default=None)
    base_url: Optional[str] = Field(default=None, max_length=255)
    config: dict[str, Any] = Field(default_factory=dict, sa_column=Column(JSONB))
    is_active: bool = Field(default=True)
    created_at: datetime = Field(default_factory=datetime.utcnow)
    updated_at: datetime = Field(default_factory=datetime.utcnow)


class Model(SQLModel, table=True):
    """Available model."""

    __tablename__ = "models"

    id: UUID = Field(default_factory=generate_uuid, primary_key=True)
    provider_id: UUID = Field(foreign_key="model_providers.id")
    name: str = Field(max_length=100)
    display_name: Optional[str] = Field(default=None, max_length=100)
    model_type: str = Field(default="chat", max_length=50)
    max_tokens: int = Field(default=4096)
    supports_vision: bool = Field(default=False)
    supports_tools: bool = Field(default=True)
    pricing_input: Optional[float] = Field(default=None)
    pricing_output: Optional[float] = Field(default=None)
    config: dict[str, Any] = Field(default_factory=dict, sa_column=Column(JSONB))
    is_active: bool = Field(default=True)
    created_at: datetime = Field(default_factory=datetime.utcnow)


# ============================================
# Agent Configuration
# ============================================

class Agent(SQLModel, table=True):
    """Agent definition."""

    __tablename__ = "agents"

    id: UUID = Field(default_factory=generate_uuid, primary_key=True)
    name: str = Field(max_length=100)
    display_name: Optional[str] = Field(default=None, max_length=100)
    description: Optional[str] = Field(default=None)
    system_prompt: Optional[str] = Field(default=None)
    model_id: Optional[UUID] = Field(default=None, foreign_key="models.id")
    permission_mode: str = Field(default="interactive", max_length=50)
    max_turns: int = Field(default=50)
    tools: list[str] = Field(default_factory=list, sa_column=Column(JSONB))
    skills: list[str] = Field(default_factory=list, sa_column=Column(JSONB))
    mcp_servers: list[dict[str, Any]] = Field(default_factory=list, sa_column=Column(JSONB))
    config: dict[str, Any] = Field(default_factory=dict, sa_column=Column(JSONB))
    owner_id: Optional[UUID] = Field(default=None, foreign_key="users.id")
    is_template: bool = Field(default=False)
    is_active: bool = Field(default=True)
    created_at: datetime = Field(default_factory=datetime.utcnow)
    updated_at: datetime = Field(default_factory=datetime.utcnow)


class AgentTeam(SQLModel, table=True):
    """Agent team definition."""

    __tablename__ = "agent_teams"

    id: UUID = Field(default_factory=generate_uuid, primary_key=True)
    name: str = Field(max_length=100)
    description: Optional[str] = Field(default=None)
    config: dict[str, Any] = Field(default_factory=dict, sa_column=Column(JSONB))
    owner_id: Optional[UUID] = Field(default=None, foreign_key="users.id")
    is_active: bool = Field(default=True)
    created_at: datetime = Field(default_factory=datetime.utcnow)
    updated_at: datetime = Field(default_factory=datetime.utcnow)


class TeamMember(SQLModel, table=True):
    """Team member association."""

    __tablename__ = "team_members"

    team_id: UUID = Field(foreign_key="agent_teams.id", primary_key=True)
    agent_id: UUID = Field(foreign_key="agents.id", primary_key=True)
    role: str = Field(default="member", max_length=50)
    priority: int = Field(default=0)
    config: dict[str, Any] = Field(default_factory=dict, sa_column=Column(JSONB))


# ============================================
# Session Management
# ============================================

class Session(SQLModel, table=True):
    """Session model."""

    __tablename__ = "sessions"

    id: UUID = Field(default_factory=generate_uuid, primary_key=True)
    agent_id: Optional[UUID] = Field(default=None, foreign_key="agents.id")
    team_id: Optional[UUID] = Field(default=None, foreign_key="agent_teams.id")
    title: Optional[str] = Field(default=None, max_length=255)
    worktree_path: Optional[str] = Field(default=None, max_length=500)
    initial_prompt: Optional[str] = Field(default=None)
    status: str = Field(default="active", max_length=50)
    messages: list[dict[str, Any]] = Field(default_factory=list, sa_column=Column(JSONB))
    session_metadata: dict[str, Any] = Field(default_factory=dict, sa_column=Column(JSONB, name="metadata"))
    owner_id: Optional[UUID] = Field(default=None, foreign_key="users.id")
    created_at: datetime = Field(default_factory=datetime.utcnow)
    updated_at: datetime = Field(default_factory=datetime.utcnow)
    completed_at: Optional[datetime] = Field(default=None)


class SessionSnapshot(SQLModel, table=True):
    """Session snapshot for checkpoint/restore."""

    __tablename__ = "session_snapshots"

    id: UUID = Field(default_factory=generate_uuid, primary_key=True)
    session_id: UUID = Field(foreign_key="sessions.id")
    name: Optional[str] = Field(default=None, max_length=100)
    description: Optional[str] = Field(default=None)
    messages: list[dict[str, Any]] = Field(sa_column=Column(JSONB))
    session_metadata: dict[str, Any] = Field(default_factory=dict, sa_column=Column(JSONB, name="metadata"))
    created_at: datetime = Field(default_factory=datetime.utcnow)


# ============================================
# Worktree Management
# ============================================

class Worktree(SQLModel, table=True):
    """Worktree record."""

    __tablename__ = "worktrees"

    id: UUID = Field(default_factory=generate_uuid, primary_key=True)
    name: str = Field(max_length=100, unique=True)
    path: str = Field(max_length=500)
    base_branch: Optional[str] = Field(default=None, max_length=255)
    current_branch: Optional[str] = Field(default=None, max_length=255)
    status: str = Field(default="active", max_length=50)
    owner_id: Optional[UUID] = Field(default=None, foreign_key="users.id")
    created_at: datetime = Field(default_factory=datetime.utcnow)
    updated_at: datetime = Field(default_factory=datetime.utcnow)


class WorktreeSession(SQLModel, table=True):
    """Worktree-Session association."""

    __tablename__ = "worktree_sessions"

    worktree_id: UUID = Field(foreign_key="worktrees.id", primary_key=True)
    session_id: UUID = Field(foreign_key="sessions.id", primary_key=True)


# ============================================
# Skills Management
# ============================================

class Skill(SQLModel, table=True):
    """Skill definition."""

    __tablename__ = "skills"

    id: UUID = Field(default_factory=generate_uuid, primary_key=True)
    name: str = Field(max_length=100, unique=True)
    display_name: Optional[str] = Field(default=None, max_length=100)
    description: Optional[str] = Field(default=None)
    category: Optional[str] = Field(default=None, max_length=50)
    tools: list[str] = Field(default_factory=list, sa_column=Column(JSONB))
    workflows: list[str] = Field(default_factory=list, sa_column=Column(JSONB))
    references: list[str] = Field(default_factory=list, sa_column=Column(JSONB))
    hooks: dict[str, Any] = Field(default_factory=dict, sa_column=Column(JSONB))
    config: dict[str, Any] = Field(default_factory=dict, sa_column=Column(JSONB))
    is_builtin: bool = Field(default=False)
    is_active: bool = Field(default=True)
    owner_id: Optional[UUID] = Field(default=None, foreign_key="users.id")
    created_at: datetime = Field(default_factory=datetime.utcnow)
    updated_at: datetime = Field(default_factory=datetime.utcnow)


class AgentSkill(SQLModel, table=True):
    """Agent-Skill association."""

    __tablename__ = "agent_skills"

    agent_id: UUID = Field(foreign_key="agents.id", primary_key=True)
    skill_id: UUID = Field(foreign_key="skills.id", primary_key=True)
    priority: int = Field(default=0)
    config: dict[str, Any] = Field(default_factory=dict, sa_column=Column(JSONB))


# ============================================
# MCP Server Management
# ============================================

class MCPServer(SQLModel, table=True):
    """MCP Server definition."""

    __tablename__ = "mcp_servers"

    id: UUID = Field(default_factory=generate_uuid, primary_key=True)
    name: str = Field(max_length=100, unique=True)
    display_name: Optional[str] = Field(default=None, max_length=100)
    description: Optional[str] = Field(default=None)
    transport: str = Field(max_length=50)  # stdio, http, websocket
    command: Optional[str] = Field(default=None, max_length=255)
    url: Optional[str] = Field(default=None, max_length=500)
    env: dict[str, str] = Field(default_factory=dict, sa_column=Column(JSONB))
    config: dict[str, Any] = Field(default_factory=dict, sa_column=Column(JSONB))
    is_builtin: bool = Field(default=False)
    is_active: bool = Field(default=True)
    owner_id: Optional[UUID] = Field(default=None, foreign_key="users.id")
    created_at: datetime = Field(default_factory=datetime.utcnow)
    updated_at: datetime = Field(default_factory=datetime.utcnow)


class AgentMCPServer(SQLModel, table=True):
    """Agent-MCP Server association."""

    __tablename__ = "agent_mcp_servers"

    agent_id: UUID = Field(foreign_key="agents.id", primary_key=True)
    mcp_server_id: UUID = Field(foreign_key="mcp_servers.id", primary_key=True)
    config: dict[str, Any] = Field(default_factory=dict, sa_column=Column(JSONB))


# ============================================
# Execution Logs
# ============================================

class ExecutionLog(SQLModel, table=True):
    """Agent execution record."""

    __tablename__ = "execution_logs"

    id: UUID = Field(default_factory=generate_uuid, primary_key=True)
    session_id: UUID = Field(foreign_key="sessions.id")
    agent_id: Optional[UUID] = Field(default=None, foreign_key="agents.id")
    model_id: Optional[UUID] = Field(default=None, foreign_key="models.id")
    action: Optional[str] = Field(default=None, max_length=100)
    input: Optional[str] = Field(default=None)
    output: Optional[str] = Field(default=None)
    tokens_input: Optional[int] = Field(default=None)
    tokens_output: Optional[int] = Field(default=None)
    duration_ms: Optional[int] = Field(default=None)
    status: Optional[str] = Field(default=None, max_length=50)
    error_message: Optional[str] = Field(default=None)
    created_at: datetime = Field(default_factory=datetime.utcnow)


class TokenUsage(SQLModel, table=True):
    """Token usage statistics."""

    __tablename__ = "token_usage"

    id: UUID = Field(default_factory=generate_uuid, primary_key=True)
    user_id: Optional[UUID] = Field(default=None, foreign_key="users.id")
    session_id: Optional[UUID] = Field(default=None, foreign_key="sessions.id")
    model_id: Optional[UUID] = Field(default=None, foreign_key="models.id")
    tokens_input: int = Field(default=0)
    tokens_output: int = Field(default=0)
    cost_input: float = Field(default=0.0)
    cost_output: float = Field(default=0.0)
    created_at: datetime = Field(default_factory=datetime.utcnow)


# ============================================
# File Change Tracking
# ============================================

class FileChange(SQLModel, table=True):
    """File change record."""

    __tablename__ = "file_changes"

    id: UUID = Field(default_factory=generate_uuid, primary_key=True)
    session_id: UUID = Field(foreign_key="sessions.id")
    file_path: str = Field(max_length=1000)
    change_type: str = Field(max_length=20)  # create, modify, delete
    old_content: Optional[str] = Field(default=None)
    new_content: Optional[str] = Field(default=None)
    diff: Optional[str] = Field(default=None)
    agent_id: Optional[UUID] = Field(default=None, foreign_key="agents.id")
    created_at: datetime = Field(default_factory=datetime.utcnow)