"""Session management routes."""

from datetime import datetime
from typing import Annotated, Any
from uuid import UUID

from fastapi import APIRouter, Depends, HTTPException, Query, status
from pydantic import BaseModel, Field
from sqlalchemy import select
from sqlalchemy.ext.asyncio import AsyncSession

from app.db import get_session
from app.models import Session, SessionSnapshot, Agent, AgentTeam, Worktree
from app.routes.auth import get_current_active_user, User

router = APIRouter()


# ============================================
# Request/Response Models
# ============================================


class SessionCreate(BaseModel):
    """Session creation request."""

    agent_id: UUID | None = None
    team_id: UUID | None = None
    title: str | None = Field(default=None, max_length=255)
    worktree_path: str | None = Field(default=None, max_length=500)
    initial_prompt: str | None = None
    metadata: dict[str, Any] = Field(default_factory=dict)


class SessionUpdate(BaseModel):
    """Session update request."""

    title: str | None = Field(default=None, max_length=255)
    status: str | None = Field(default=None, max_length=50)
    metadata: dict[str, Any] | None = None


class MessageCreate(BaseModel):
    """Message creation request."""

    role: str = Field(..., max_length=20)
    content: str
    tokens_used: int | None = None
    metadata: dict[str, Any] = Field(default_factory=dict)


class MessageResponse(BaseModel):
    """Message response model."""

    id: str
    role: str
    content: str
    tokens_used: int | None
    created_at: str
    metadata: dict[str, Any]


class SessionResponse(BaseModel):
    """Session response model."""

    id: UUID
    agent_id: UUID | None
    team_id: UUID | None
    title: str | None
    worktree_path: str | None
    initial_prompt: str | None
    status: str
    messages: list[dict[str, Any]]
    metadata: dict[str, Any]
    owner_id: UUID | None
    created_at: datetime
    updated_at: datetime
    completed_at: datetime | None

    class Config:
        from_attributes = True


class SessionListResponse(BaseModel):
    """Paginated session list response."""

    items: list[SessionResponse]
    total: int
    page: int
    page_size: int
    pages: int


class SnapshotCreate(BaseModel):
    """Snapshot creation request."""

    name: str | None = Field(default=None, max_length=100)
    description: str | None = None


class SnapshotResponse(BaseModel):
    """Snapshot response model."""

    id: UUID
    session_id: UUID
    name: str | None
    description: str | None
    message_count: int
    created_at: datetime

    class Config:
        from_attributes = True


# ============================================
# Session Endpoints
# ============================================


@router.post("", response_model=SessionResponse, status_code=status.HTTP_201_CREATED)
async def create_session(
    session_create: SessionCreate,
    session: Annotated[AsyncSession, Depends(get_session)],
    current_user: Annotated[User, Depends(get_current_active_user)],
) -> Session:
    """Create a new session.

    P0-003: Session 创建与持久化
    """
    # Validate agent_id if provided
    if session_create.agent_id:
        result = await session.execute(
            select(Agent).where(
                Agent.id == session_create.agent_id,
                Agent.owner_id == current_user.id,
            )
        )
        if not result.scalar_one_or_none():
            raise HTTPException(status_code=400, detail="Invalid agent_id")

    # Validate team_id if provided
    if session_create.team_id:
        result = await session.execute(
            select(AgentTeam).where(
                AgentTeam.id == session_create.team_id,
                AgentTeam.owner_id == current_user.id,
            )
        )
        if not result.scalar_one_or_none():
            raise HTTPException(status_code=400, detail="Invalid team_id")

    # Create session
    new_session = Session(
        agent_id=session_create.agent_id,
        team_id=session_create.team_id,
        title=session_create.title,
        worktree_path=session_create.worktree_path,
        initial_prompt=session_create.initial_prompt,
        status="active",
        messages=[],
        metadata=session_create.metadata,
        owner_id=current_user.id,
    )
    session.add(new_session)
    await session.flush()
    await session.refresh(new_session)
    return new_session


@router.get("", response_model=SessionListResponse)
async def list_sessions(
    session: Annotated[AsyncSession, Depends(get_session)],
    current_user: Annotated[User, Depends(get_current_active_user)],
    page: int = Query(default=1, ge=1),
    page_size: int = Query(default=20, ge=1, le=100),
    status_filter: str | None = Query(default=None, alias="status"),
    agent_id: UUID | None = None,
    team_id: UUID | None = None,
    search: str | None = None,
) -> dict[str, Any]:
    """List sessions with pagination and filters.

    P0-003: Session 持久化 - 列表查看
    """
    query = select(Session).where(Session.owner_id == current_user.id)

    if status_filter:
        query = query.where(Session.status == status_filter)
    if agent_id:
        query = query.where(Session.agent_id == agent_id)
    if team_id:
        query = query.where(Session.team_id == team_id)
    if search:
        query = query.where(Session.title.ilike(f"%{search}%"))

    # Count total
    count_query = select(Session).where(Session.owner_id == current_user.id)
    if status_filter:
        count_query = count_query.where(Session.status == status_filter)
    if agent_id:
        count_query = count_query.where(Session.agent_id == agent_id)
    if team_id:
        count_query = count_query.where(Session.team_id == team_id)
    if search:
        count_query = count_query.where(Session.title.ilike(f"%{search}%"))

    total = len((await session.execute(count_query)).all())
    pages = (total + page_size - 1) // page_size

    # Paginate
    query = query.offset((page - 1) * page_size).limit(page_size).order_by(Session.updated_at.desc())
    result = await session.execute(query)
    sessions = result.scalars().all()

    return {
        "items": sessions,
        "total": total,
        "page": page,
        "page_size": page_size,
        "pages": pages,
    }


@router.get("/{session_id}", response_model=SessionResponse)
async def get_session(
    session_id: UUID,
    session: Annotated[AsyncSession, Depends(get_session)],
    current_user: Annotated[User, Depends(get_current_active_user)],
) -> Session:
    """Get session by ID.

    P0-004: Session 恢复 - 获取完整对话历史
    """
    result = await session.execute(
        select(Session).where(Session.id == session_id, Session.owner_id == current_user.id)
    )
    sess = result.scalar_one_or_none()
    if not sess:
        raise HTTPException(status_code=404, detail="Session not found")
    return sess


@router.put("/{session_id}", response_model=SessionResponse)
async def update_session(
    session_id: UUID,
    session_update: SessionUpdate,
    session: Annotated[AsyncSession, Depends(get_session)],
    current_user: Annotated[User, Depends(get_current_active_user)],
) -> Session:
    """Update session.

    P0-003: Session 持久化 - 更新
    """
    result = await session.execute(
        select(Session).where(Session.id == session_id, Session.owner_id == current_user.id)
    )
    sess = result.scalar_one_or_none()
    if not sess:
        raise HTTPException(status_code=404, detail="Session not found")

    update_data = session_update.model_dump(exclude_unset=True)

    for key, value in update_data.items():
        setattr(sess, key, value)

    sess.updated_at = datetime.utcnow()

    # Handle status changes
    if session_update.status == "completed" and sess.status != "completed":
        sess.completed_at = datetime.utcnow()

    await session.flush()
    await session.refresh(sess)
    return sess


@router.delete("/{session_id}", status_code=status.HTTP_204_NO_CONTENT)
async def delete_session(
    session_id: UUID,
    session: Annotated[AsyncSession, Depends(get_session)],
    current_user: Annotated[User, Depends(get_current_active_user)],
) -> None:
    """Delete session.

    P0-003: Session 持久化 - 删除
    """
    result = await session.execute(
        select(Session).where(Session.id == session_id, Session.owner_id == current_user.id)
    )
    sess = result.scalar_one_or_none()
    if not sess:
        raise HTTPException(status_code=404, detail="Session not found")

    await session.delete(sess)
    await session.flush()


# ============================================
# Message Endpoints
# ============================================


@router.post("/{session_id}/messages", response_model=SessionResponse)
async def send_message(
    session_id: UUID,
    message_create: MessageCreate,
    session: Annotated[AsyncSession, Depends(get_session)],
    current_user: Annotated[User, Depends(get_current_active_user)],
) -> Session:
    """Send a message to session.

    P0-003: Session 创建与持久化 - 发送消息
    """
    result = await session.execute(
        select(Session).where(Session.id == session_id, Session.owner_id == current_user.id)
    )
    sess = result.scalar_one_or_none()
    if not sess:
        raise HTTPException(status_code=404, detail="Session not found")

    # Validate session is active
    if sess.status != "active":
        raise HTTPException(status_code=400, detail="Session is not active")

    # Add message to session
    message = {
        "id": str(UUID(int=len(sess.messages) + 1)),
        "role": message_create.role,
        "content": message_create.content,
        "tokens_used": message_create.tokens_used,
        "created_at": datetime.utcnow().isoformat(),
        "metadata": message_create.metadata,
    }
    sess.messages.append(message)
    sess.updated_at = datetime.utcnow()

    await session.flush()
    await session.refresh(sess)
    return sess


@router.get("/{session_id}/messages", response_model=list[MessageResponse])
async def get_messages(
    session_id: UUID,
    session: Annotated[AsyncSession, Depends(get_session)],
    current_user: Annotated[User, Depends(get_current_active_user)],
) -> list[dict[str, Any]]:
    """Get message history.

    P0-004: Session 恢复 - 获取消息历史
    """
    result = await session.execute(
        select(Session).where(Session.id == session_id, Session.owner_id == current_user.id)
    )
    sess = result.scalar_one_or_none()
    if not sess:
        raise HTTPException(status_code=404, detail="Session not found")

    return sess.messages


# ============================================
# Snapshot Endpoints (P0-004: Session 恢复)
# ============================================


@router.post("/{session_id}/snapshots", response_model=SnapshotResponse, status_code=status.HTTP_201_CREATED)
async def create_snapshot(
    session_id: UUID,
    snapshot_create: SnapshotCreate,
    session: Annotated[AsyncSession, Depends(get_session)],
    current_user: Annotated[User, Depends(get_current_active_user)],
) -> SessionSnapshot:
    """Create a session snapshot for checkpoint.

    P0-004: Session 恢复 - 创建快照
    """
    result = await session.execute(
        select(Session).where(Session.id == session_id, Session.owner_id == current_user.id)
    )
    sess = result.scalar_one_or_none()
    if not sess:
        raise HTTPException(status_code=404, detail="Session not found")

    snapshot = SessionSnapshot(
        session_id=session_id,
        name=snapshot_create.name,
        description=snapshot_create.description,
        messages=sess.messages.copy(),
        metadata=sess.metadata.copy(),
    )
    session.add(snapshot)
    await session.flush()
    await session.refresh(snapshot)
    return snapshot


@router.get("/{session_id}/snapshots", response_model=list[SnapshotResponse])
async def list_snapshots(
    session_id: UUID,
    session: Annotated[AsyncSession, Depends(get_session)],
    current_user: Annotated[User, Depends(get_current_active_user)],
) -> list[SessionSnapshot]:
    """List session snapshots.

    P0-004: Session 恢复 - 快照列表
    """
    result = await session.execute(
        select(Session).where(Session.id == session_id, Session.owner_id == current_user.id)
    )
    if not result.scalar_one_or_none():
        raise HTTPException(status_code=404, detail="Session not found")

    result = await session.execute(
        select(SessionSnapshot).where(SessionSnapshot.session_id == session_id).order_by(SessionSnapshot.created_at.desc())
    )
    return list(result.scalars().all())


@router.post("/{session_id}/snapshots/{snapshot_id}/restore", response_model=SessionResponse)
async def restore_snapshot(
    session_id: UUID,
    snapshot_id: UUID,
    session: Annotated[AsyncSession, Depends(get_session)],
    current_user: Annotated[User, Depends(get_current_active_user)],
) -> Session:
    """Restore session from snapshot.

    P0-004: Session 恢复 - 从快照恢复
    """
    result = await session.execute(
        select(Session).where(Session.id == session_id, Session.owner_id == current_user.id)
    )
    sess = result.scalar_one_or_none()
    if not sess:
        raise HTTPException(status_code=404, detail="Session not found")

    result = await session.execute(
        select(SessionSnapshot).where(
            SessionSnapshot.id == snapshot_id,
            SessionSnapshot.session_id == session_id,
        )
    )
    snapshot = result.scalar_one_or_none()
    if not snapshot:
        raise HTTPException(status_code=404, detail="Snapshot not found")

    # Restore messages and metadata
    sess.messages = snapshot.messages.copy()
    sess.metadata = snapshot.metadata.copy()
    sess.updated_at = datetime.utcnow()

    await session.flush()
    await session.refresh(sess)
    return sess