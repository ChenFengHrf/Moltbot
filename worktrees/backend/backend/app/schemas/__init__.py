"""Pydantic schemas for API request/response models."""

from datetime import datetime
from typing import Any, Optional
from uuid import UUID

from pydantic import BaseModel, EmailStr, Field


# ============================================
# Base Schemas
# ============================================

class BaseResponse(BaseModel):
    """Base response schema."""

    class Config:
        from_attributes = True


# ============================================
# User Schemas
# ============================================

class UserBase(BaseModel):
    """Base user schema."""

    username: str = Field(..., min_length=3, max_length=50)
    email: EmailStr
    full_name: Optional[str] = Field(None, max_length=100)


class UserCreate(UserBase):
    """User creation schema."""

    password: str = Field(..., min_length=8, max_length=100)


class UserUpdate(BaseModel):
    """User update schema."""

    full_name: Optional[str] = Field(None, max_length=100)
    avatar_url: Optional[str] = Field(None, max_length=500)


class UserResponse(UserBase):
    """User response schema."""

    id: UUID
    avatar_url: Optional[str] = None
    is_active: bool = True
    roles: list[str] = []
    created_at: datetime


# ============================================
# Auth Schemas
# ============================================

class LoginRequest(BaseModel):
    """Login request schema."""

    username: str = Field(..., min_length=1)
    password: str = Field(..., min_length=1)


class TokenResponse(BaseModel):
    """Token response schema."""

    access_token: str
    token_type: str = "bearer"
    expires_in: int


class RefreshTokenRequest(BaseModel):
    """Refresh token request schema."""

    refresh_token: str


# ============================================
# Model Provider Schemas
# ============================================

class ModelResponse(BaseModel):
    """Model response schema."""

    id: UUID
    name: str
    display_name: Optional[str] = None
    model_type: str = "chat"
    max_tokens: int = 4096
    supports_vision: bool = False
    supports_tools: bool = True


class ModelProviderCreate(BaseModel):
    """Model provider creation schema."""

    name: str = Field(..., max_length=100)
    display_name: Optional[str] = Field(None, max_length=100)
    api_key: Optional[str] = None
    base_url: Optional[str] = Field(None, max_length=255)
    config: dict[str, Any] = Field(default_factory=dict)


class ModelProviderUpdate(BaseModel):
    """Model provider update schema."""

    display_name: Optional[str] = Field(None, max_length=100)
    api_key: Optional[str] = None
    is_active: Optional[bool] = None


class ModelProviderResponse(BaseModel):
    """Model provider response schema."""

    id: UUID
    name: str
    display_name: Optional[str] = None
    is_active: bool = True
    models: list[ModelResponse] = []


# ============================================
# Agent Schemas
# ============================================

class AgentBase(BaseModel):
    """Base agent schema."""

    name: str = Field(..., max_length=100)
    display_name: Optional[str] = Field(None, max_length=100)
    description: Optional[str] = None


class AgentCreate(AgentBase):
    """Agent creation schema."""

    system_prompt: Optional[str] = None
    model_id: Optional[UUID] = None
    permission_mode: str = Field(default="interactive", max_length=50)
    max_turns: int = Field(default=50, ge=1, le=1000)
    tools: list[str] = Field(default_factory=list)
    skills: list[str] = Field(default_factory=list)
    mcp_servers: list[dict[str, Any]] = Field(default_factory=list)
    config: dict[str, Any] = Field(default_factory=dict)


class AgentUpdate(BaseModel):
    """Agent update schema."""

    display_name: Optional[str] = Field(None, max_length=100)
    description: Optional[str] = None
    system_prompt: Optional[str] = None
    model_id: Optional[UUID] = None
    permission_mode: Optional[str] = Field(None, max_length=50)
    max_turns: Optional[int] = Field(None, ge=1, le=1000)
    tools: Optional[list[str]] = None
    skills: Optional[list[str]] = None
    is_active: Optional[bool] = None


class SkillSummary(BaseModel):
    """Skill summary for agent response."""

    id: UUID
    name: str
    display_name: Optional[str] = None


class MCPServerSummary(BaseModel):
    """MCP server summary for agent response."""

    id: UUID
    name: str
    transport: str


class ModelSummary(BaseModel):
    """Model summary for agent response."""

    id: UUID
    name: str
    display_name: Optional[str] = None


class ModelWithProvider(ModelSummary):
    """Model with provider info."""

    provider: Optional[dict[str, Any]] = None


class AgentResponse(AgentBase):
    """Agent response schema."""

    id: UUID
    system_prompt: Optional[str] = None
    model: Optional[ModelWithProvider] = None
    permission_mode: str = "interactive"
    max_turns: int = 50
    tools: list[str] = []
    skills: list[SkillSummary] = []
    mcp_servers: list[MCPServerSummary] = []
    config: dict[str, Any] = {}
    owner_id: Optional[UUID] = None
    is_template: bool = False
    is_active: bool = True
    created_at: datetime
    updated_at: datetime


class AgentListResponse(BaseModel):
    """Agent list item response."""

    id: UUID
    name: str
    display_name: Optional[str] = None
    description: Optional[str] = None
    model: Optional[ModelSummary] = None
    permission_mode: str = "interactive"
    tools: list[str] = []
    skills: list[str] = []
    is_template: bool = False
    is_active: bool = True
    created_at: datetime


class AgentInstantiateRequest(BaseModel):
    """Agent instantiation request."""

    name: str = Field(..., max_length=100)
    config_overrides: dict[str, Any] = Field(default_factory=dict)


# ============================================
# Session Schemas
# ============================================

class SessionBase(BaseModel):
    """Base session schema."""

    title: Optional[str] = Field(None, max_length=255)
    initial_prompt: Optional[str] = None


class SessionCreate(SessionBase):
    """Session creation schema."""

    agent_id: Optional[UUID] = None
    team_id: Optional[UUID] = None
    worktree_name: Optional[str] = Field(None, max_length=100)
    config: dict[str, Any] = Field(default_factory=dict)


class SessionUpdate(BaseModel):
    """Session update schema."""

    title: Optional[str] = Field(None, max_length=255)
    metadata: Optional[dict[str, Any]] = None


class AgentSummary(BaseModel):
    """Agent summary for session response."""

    id: UUID
    name: str
    display_name: Optional[str] = None


class TeamSummary(BaseModel):
    """Team summary for session response."""

    id: UUID
    name: str


class WorktreeSummary(BaseModel):
    """Worktree summary for session response."""

    id: UUID
    name: str
    path: str


class MessageResponse(BaseModel):
    """Message response schema."""

    id: UUID
    role: str
    content: Optional[str] = None
    tool_calls: Optional[list[dict[str, Any]]] = None
    created_at: datetime


class SessionResponse(SessionBase):
    """Session response schema."""

    id: UUID
    agent: Optional[AgentSummary] = None
    team: Optional[TeamSummary] = None
    worktree: Optional[WorktreeSummary] = None
    status: str = "active"
    messages: list[MessageResponse] = []
    metadata: dict[str, Any] = {}
    created_at: datetime
    updated_at: datetime


class SessionListResponse(BaseModel):
    """Session list item response."""

    id: UUID
    agent: Optional[AgentSummary] = None
    title: Optional[str] = None
    status: str = "active"
    created_at: datetime
    updated_at: datetime


class MessageCreate(BaseModel):
    """Message creation schema."""

    content: str = Field(..., min_length=1)
    stream: bool = False


class SnapshotCreate(BaseModel):
    """Snapshot creation schema."""

    name: Optional[str] = Field(None, max_length=100)
    description: Optional[str] = None


class SnapshotResponse(BaseModel):
    """Snapshot response schema."""

    id: UUID
    name: Optional[str] = None
    description: Optional[str] = None
    created_at: datetime


# ============================================
# Pagination Schemas
# ============================================

class PaginatedResponse(BaseModel):
    """Generic paginated response."""

    total: int
    page: int = 1
    page_size: int = 20


class AgentPaginatedResponse(PaginatedResponse):
    """Paginated agent list response."""

    items: list[AgentListResponse]


class SessionPaginatedResponse(PaginatedResponse):
    """Paginated session list response."""

    items: list[SessionListResponse]


class ModelProviderPaginatedResponse(PaginatedResponse):
    """Paginated model provider list response."""

    items: list[ModelProviderResponse]


# ============================================
# Error Schemas
# ============================================

class ErrorDetail(BaseModel):
    """Error detail schema."""

    code: str
    message: str
    details: Optional[dict[str, Any]] = None


class ErrorResponse(BaseModel):
    """Error response schema."""

    error: ErrorDetail