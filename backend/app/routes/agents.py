"""Agent management routes."""

from datetime import datetime
from typing import Annotated, Any
from uuid import UUID

from fastapi import APIRouter, Depends, HTTPException, Query, status
from pydantic import BaseModel, Field
from sqlalchemy import select
from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy.orm import selectinload

from app.db import get_session
from app.models import Agent, AgentTeam, TeamMember, Model, AgentSkill, Skill
from app.routes.auth import get_current_active_user, User

router = APIRouter()


# ============================================
# Request/Response Models
# ============================================


class AgentCreate(BaseModel):
    """Agent creation request."""

    name: str = Field(..., min_length=1, max_length=100)
    display_name: str | None = Field(default=None, max_length=100)
    description: str | None = None
    system_prompt: str | None = None
    model_id: UUID | None = None
    permission_mode: str = Field(default="interactive", max_length=50)
    max_turns: int = Field(default=50, ge=1, le=1000)
    tools: list[str] = Field(default_factory=list)
    skills: list[str] = Field(default_factory=list)
    mcp_servers: list[dict[str, Any]] = Field(default_factory=list)
    config: dict[str, Any] = Field(default_factory=dict)
    is_template: bool = False


class AgentUpdate(BaseModel):
    """Agent update request."""

    name: str | None = Field(default=None, max_length=100)
    display_name: str | None = Field(default=None, max_length=100)
    description: str | None = None
    system_prompt: str | None = None
    model_id: UUID | None = None
    permission_mode: str | None = Field(default=None, max_length=50)
    max_turns: int | None = Field(default=None, ge=1, le=1000)
    tools: list[str] | None = None
    skills: list[str] | None = None
    mcp_servers: list[dict[str, Any]] | None = None
    config: dict[str, Any] | None = None
    is_active: bool | None = None


class AgentResponse(BaseModel):
    """Agent response model."""

    id: UUID
    name: str
    display_name: str | None
    description: str | None
    system_prompt: str | None
    model_id: UUID | None
    permission_mode: str
    max_turns: int
    tools: list[str]
    skills: list[str]
    mcp_servers: list[dict[str, Any]]
    config: dict[str, Any]
    owner_id: UUID | None
    is_template: bool
    is_active: bool
    created_at: datetime
    updated_at: datetime

    class Config:
        from_attributes = True


class AgentListResponse(BaseModel):
    """Paginated agent list response."""

    items: list[AgentResponse]
    total: int
    page: int
    page_size: int
    pages: int


class TeamCreate(BaseModel):
    """Agent team creation request."""

    name: str = Field(..., min_length=1, max_length=100)
    description: str | None = None
    config: dict[str, Any] = Field(default_factory=dict)
    members: list[dict[str, Any]] = Field(default_factory=list)


class TeamUpdate(BaseModel):
    """Agent team update request."""

    name: str | None = Field(default=None, max_length=100)
    description: str | None = None
    config: dict[str, Any] | None = None
    is_active: bool | None = None


class TeamMemberResponse(BaseModel):
    """Team member response."""

    agent_id: UUID
    agent_name: str
    role: str
    priority: int
    config: dict[str, Any]


class TeamResponse(BaseModel):
    """Agent team response model."""

    id: UUID
    name: str
    description: str | None
    config: dict[str, Any]
    owner_id: UUID | None
    is_active: bool
    members: list[TeamMemberResponse]
    created_at: datetime
    updated_at: datetime

    class Config:
        from_attributes = True


class TeamListResponse(BaseModel):
    """Paginated team list response."""

    items: list[TeamResponse]
    total: int
    page: int
    page_size: int
    pages: int


# ============================================
# Agent Endpoints
# ============================================


@router.post("", response_model=AgentResponse, status_code=status.HTTP_201_CREATED)
async def create_agent(
    agent_create: AgentCreate,
    session: Annotated[AsyncSession, Depends(get_session)],
    current_user: Annotated[User, Depends(get_current_active_user)],
) -> Agent:
    """Create a new agent."""
    # Check if agent name already exists for this user
    result = await session.execute(
        select(Agent).where(
            Agent.name == agent_create.name,
            Agent.owner_id == current_user.id,
        )
    )
    if result.scalar_one_or_none():
        raise HTTPException(status_code=400, detail="Agent with this name already exists")

    # Validate model_id if provided
    if agent_create.model_id:
        result = await session.execute(select(Model).where(Model.id == agent_create.model_id))
        if not result.scalar_one_or_none():
            raise HTTPException(status_code=400, detail="Invalid model_id")

    agent = Agent(
        name=agent_create.name,
        display_name=agent_create.display_name,
        description=agent_create.description,
        system_prompt=agent_create.system_prompt,
        model_id=agent_create.model_id,
        permission_mode=agent_create.permission_mode,
        max_turns=agent_create.max_turns,
        tools=agent_create.tools,
        skills=agent_create.skills,
        mcp_servers=agent_create.mcp_servers,
        config=agent_create.config,
        owner_id=current_user.id,
        is_template=agent_create.is_template,
    )
    session.add(agent)
    await session.flush()
    await session.refresh(agent)
    return agent


@router.get("", response_model=AgentListResponse)
async def list_agents(
    session: Annotated[AsyncSession, Depends(get_session)],
    current_user: Annotated[User, Depends(get_current_active_user)],
    page: int = Query(default=1, ge=1),
    page_size: int = Query(default=20, ge=1, le=100),
    is_template: bool | None = None,
    is_active: bool | None = None,
    search: str | None = None,
) -> dict[str, Any]:
    """List agents with pagination and filters."""
    query = select(Agent).where(Agent.owner_id == current_user.id)

    if is_template is not None:
        query = query.where(Agent.is_template == is_template)
    if is_active is not None:
        query = query.where(Agent.is_active == is_active)
    if search:
        query = query.where(Agent.name.ilike(f"%{search}%"))

    # Count total
    count_query = select(Agent).where(Agent.owner_id == current_user.id)
    if is_template is not None:
        count_query = count_query.where(Agent.is_template == is_template)
    if is_active is not None:
        count_query = count_query.where(Agent.is_active == is_active)
    if search:
        count_query = count_query.where(Agent.name.ilike(f"%{search}%"))

    total = len((await session.execute(count_query)).all())
    pages = (total + page_size - 1) // page_size

    # Paginate
    query = query.offset((page - 1) * page_size).limit(page_size).order_by(Agent.created_at.desc())
    result = await session.execute(query)
    agents = result.scalars().all()

    return {
        "items": agents,
        "total": total,
        "page": page,
        "page_size": page_size,
        "pages": pages,
    }


@router.get("/templates", response_model=list[AgentResponse])
async def list_templates(
    session: Annotated[AsyncSession, Depends(get_session)],
    current_user: Annotated[User, Depends(get_current_active_user)],
) -> list[Agent]:
    """List all agent templates."""
    result = await session.execute(
        select(Agent).where(Agent.is_template == True, Agent.is_active == True)
    )
    return list(result.scalars().all())


@router.get("/{agent_id}", response_model=AgentResponse)
async def get_agent(
    agent_id: UUID,
    session: Annotated[AsyncSession, Depends(get_session)],
    current_user: Annotated[User, Depends(get_current_active_user)],
) -> Agent:
    """Get agent by ID."""
    result = await session.execute(
        select(Agent).where(Agent.id == agent_id, Agent.owner_id == current_user.id)
    )
    agent = result.scalar_one_or_none()
    if not agent:
        raise HTTPException(status_code=404, detail="Agent not found")
    return agent


@router.patch("/{agent_id}", response_model=AgentResponse)
async def update_agent(
    agent_id: UUID,
    agent_update: AgentUpdate,
    session: Annotated[AsyncSession, Depends(get_session)],
    current_user: Annotated[User, Depends(get_current_active_user)],
) -> Agent:
    """Update agent."""
    result = await session.execute(
        select(Agent).where(Agent.id == agent_id, Agent.owner_id == current_user.id)
    )
    agent = result.scalar_one_or_none()
    if not agent:
        raise HTTPException(status_code=404, detail="Agent not found")

    update_data = agent_update.model_dump(exclude_unset=True)

    # Validate model_id if provided
    if "model_id" in update_data and update_data["model_id"]:
        result = await session.execute(select(Model).where(Model.id == update_data["model_id"]))
        if not result.scalar_one_or_none():
            raise HTTPException(status_code=400, detail="Invalid model_id")

    for key, value in update_data.items():
        setattr(agent, key, value)

    agent.updated_at = datetime.utcnow()
    await session.flush()
    await session.refresh(agent)
    return agent


@router.delete("/{agent_id}", status_code=status.HTTP_204_NO_CONTENT)
async def delete_agent(
    agent_id: UUID,
    session: Annotated[AsyncSession, Depends(get_session)],
    current_user: Annotated[User, Depends(get_current_active_user)],
) -> None:
    """Delete agent."""
    result = await session.execute(
        select(Agent).where(Agent.id == agent_id, Agent.owner_id == current_user.id)
    )
    agent = result.scalar_one_or_none()
    if not agent:
        raise HTTPException(status_code=404, detail="Agent not found")

    await session.delete(agent)
    await session.flush()


@router.post("/{agent_id}/duplicate", response_model=AgentResponse, status_code=status.HTTP_201_CREATED)
async def duplicate_agent(
    agent_id: UUID,
    session: Annotated[AsyncSession, Depends(get_session)],
    current_user: Annotated[User, Depends(get_current_active_user)],
    new_name: str | None = None,
) -> Agent:
    """Duplicate an existing agent."""
    result = await session.execute(
        select(Agent).where(Agent.id == agent_id, Agent.owner_id == current_user.id)
    )
    original = result.scalar_one_or_none()
    if not original:
        raise HTTPException(status_code=404, detail="Agent not found")

    name = new_name or f"{original.name}-copy"
    # Ensure unique name
    count = 0
    base_name = name
    while True:
        result = await session.execute(
            select(Agent).where(Agent.name == name, Agent.owner_id == current_user.id)
        )
        if not result.scalar_one_or_none():
            break
        count += 1
        name = f"{base_name}-{count}"

    new_agent = Agent(
        name=name,
        display_name=original.display_name,
        description=original.description,
        system_prompt=original.system_prompt,
        model_id=original.model_id,
        permission_mode=original.permission_mode,
        max_turns=original.max_turns,
        tools=original.tools.copy(),
        skills=original.skills.copy(),
        mcp_servers=original.mcp_servers.copy(),
        config=original.config.copy(),
        owner_id=current_user.id,
        is_template=False,
    )
    session.add(new_agent)
    await session.flush()
    await session.refresh(new_agent)
    return new_agent


# ============================================
# Agent Team Endpoints
# ============================================


@router.post("/teams", response_model=TeamResponse, status_code=status.HTTP_201_CREATED)
async def create_team(
    team_create: TeamCreate,
    session: Annotated[AsyncSession, Depends(get_session)],
    current_user: Annotated[User, Depends(get_current_active_user)],
) -> AgentTeam:
    """Create a new agent team."""
    # Check if team name already exists
    result = await session.execute(
        select(AgentTeam).where(
            AgentTeam.name == team_create.name,
            AgentTeam.owner_id == current_user.id,
        )
    )
    if result.scalar_one_or_none():
        raise HTTPException(status_code=400, detail="Team with this name already exists")

    team = AgentTeam(
        name=team_create.name,
        description=team_create.description,
        config=team_create.config,
        owner_id=current_user.id,
    )
    session.add(team)
    await session.flush()

    # Add members
    for member_data in team_create.members:
        agent_id = member_data.get("agent_id")
        if not agent_id:
            continue

        # Validate agent exists and belongs to user
        result = await session.execute(
            select(Agent).where(Agent.id == agent_id, Agent.owner_id == current_user.id)
        )
        if not result.scalar_one_or_none():
            continue

        member = TeamMember(
            team_id=team.id,
            agent_id=agent_id,
            role=member_data.get("role", "member"),
            priority=member_data.get("priority", 0),
            config=member_data.get("config", {}),
        )
        session.add(member)

    await session.flush()
    await session.refresh(team)

    # Load members for response
    result = await session.execute(
        select(TeamMember).where(TeamMember.team_id == team.id).order_by(TeamMember.priority)
    )
    members = result.scalars().all()

    return await _build_team_response(team, members, session)


@router.get("/teams", response_model=TeamListResponse)
async def list_teams(
    session: Annotated[AsyncSession, Depends(get_session)],
    current_user: Annotated[User, Depends(get_current_active_user)],
    page: int = Query(default=1, ge=1),
    page_size: int = Query(default=20, ge=1, le=100),
    is_active: bool | None = None,
    search: str | None = None,
) -> dict[str, Any]:
    """List agent teams with pagination."""
    query = select(AgentTeam).where(AgentTeam.owner_id == current_user.id)

    if is_active is not None:
        query = query.where(AgentTeam.is_active == is_active)
    if search:
        query = query.where(AgentTeam.name.ilike(f"%{search}%"))

    # Count total
    count_query = select(AgentTeam).where(AgentTeam.owner_id == current_user.id)
    if is_active is not None:
        count_query = count_query.where(AgentTeam.is_active == is_active)
    if search:
        count_query = count_query.where(AgentTeam.name.ilike(f"%{search}%"))

    total = len((await session.execute(count_query)).all())
    pages = (total + page_size - 1) // page_size

    # Paginate
    query = query.offset((page - 1) * page_size).limit(page_size).order_by(AgentTeam.created_at.desc())
    result = await session.execute(query)
    teams = result.scalars().all()

    # Build responses with members
    items = []
    for team in teams:
        result = await session.execute(
            select(TeamMember).where(TeamMember.team_id == team.id).order_by(TeamMember.priority)
        )
        members = result.scalars().all()
        items.append(await _build_team_response(team, members, session))

    return {
        "items": items,
        "total": total,
        "page": page,
        "page_size": page_size,
        "pages": pages,
    }


@router.get("/teams/{team_id}", response_model=TeamResponse)
async def get_team(
    team_id: UUID,
    session: Annotated[AsyncSession, Depends(get_session)],
    current_user: Annotated[User, Depends(get_current_active_user)],
) -> dict[str, Any]:
    """Get team by ID."""
    result = await session.execute(
        select(AgentTeam).where(AgentTeam.id == team_id, AgentTeam.owner_id == current_user.id)
    )
    team = result.scalar_one_or_none()
    if not team:
        raise HTTPException(status_code=404, detail="Team not found")

    result = await session.execute(
        select(TeamMember).where(TeamMember.team_id == team.id).order_by(TeamMember.priority)
    )
    members = result.scalars().all()

    return await _build_team_response(team, members, session)


@router.patch("/teams/{team_id}", response_model=TeamResponse)
async def update_team(
    team_id: UUID,
    team_update: TeamUpdate,
    session: Annotated[AsyncSession, Depends(get_session)],
    current_user: Annotated[User, Depends(get_current_active_user)],
) -> dict[str, Any]:
    """Update team."""
    result = await session.execute(
        select(AgentTeam).where(AgentTeam.id == team_id, AgentTeam.owner_id == current_user.id)
    )
    team = result.scalar_one_or_none()
    if not team:
        raise HTTPException(status_code=404, detail="Team not found")

    update_data = team_update.model_dump(exclude_unset=True)
    for key, value in update_data.items():
        setattr(team, key, value)

    team.updated_at = datetime.utcnow()
    await session.flush()
    await session.refresh(team)

    result = await session.execute(
        select(TeamMember).where(TeamMember.team_id == team.id).order_by(TeamMember.priority)
    )
    members = result.scalars().all()

    return await _build_team_response(team, members, session)


@router.delete("/teams/{team_id}", status_code=status.HTTP_204_NO_CONTENT)
async def delete_team(
    team_id: UUID,
    session: Annotated[AsyncSession, Depends(get_session)],
    current_user: Annotated[User, Depends(get_current_active_user)],
) -> None:
    """Delete team."""
    result = await session.execute(
        select(AgentTeam).where(AgentTeam.id == team_id, AgentTeam.owner_id == current_user.id)
    )
    team = result.scalar_one_or_none()
    if not team:
        raise HTTPException(status_code=404, detail="Team not found")

    # Delete members first
    result = await session.execute(select(TeamMember).where(TeamMember.team_id == team.id))
    for member in result.scalars().all():
        await session.delete(member)

    await session.delete(team)
    await session.flush()


@router.post("/teams/{team_id}/members", response_model=TeamMemberResponse, status_code=status.HTTP_201_CREATED)
async def add_team_member(
    team_id: UUID,
    agent_id: UUID,
    session: Annotated[AsyncSession, Depends(get_session)],
    current_user: Annotated[User, Depends(get_current_active_user)],
    role: str = "member",
    priority: int = 0,
    config: dict[str, Any] | None = None,
) -> dict[str, Any]:
    """Add an agent to a team."""
    result = await session.execute(
        select(AgentTeam).where(AgentTeam.id == team_id, AgentTeam.owner_id == current_user.id)
    )
    team = result.scalar_one_or_none()
    if not team:
        raise HTTPException(status_code=404, detail="Team not found")

    result = await session.execute(
        select(Agent).where(Agent.id == agent_id, Agent.owner_id == current_user.id)
    )
    agent = result.scalar_one_or_none()
    if not agent:
        raise HTTPException(status_code=404, detail="Agent not found")

    # Check if already a member
    result = await session.execute(
        select(TeamMember).where(TeamMember.team_id == team_id, TeamMember.agent_id == agent_id)
    )
    if result.scalar_one_or_none():
        raise HTTPException(status_code=400, detail="Agent is already a team member")

    member = TeamMember(
        team_id=team_id,
        agent_id=agent_id,
        role=role,
        priority=priority,
        config=config or {},
    )
    session.add(member)
    await session.flush()
    await session.refresh(member)

    return {
        "agent_id": agent.id,
        "agent_name": agent.name,
        "role": member.role,
        "priority": member.priority,
        "config": member.config,
    }


@router.delete("/teams/{team_id}/members/{agent_id}", status_code=status.HTTP_204_NO_CONTENT)
async def remove_team_member(
    team_id: UUID,
    agent_id: UUID,
    session: Annotated[AsyncSession, Depends(get_session)],
    current_user: Annotated[User, Depends(get_current_active_user)],
) -> None:
    """Remove an agent from a team."""
    result = await session.execute(
        select(AgentTeam).where(AgentTeam.id == team_id, AgentTeam.owner_id == current_user.id)
    )
    if not result.scalar_one_or_none():
        raise HTTPException(status_code=404, detail="Team not found")

    result = await session.execute(
        select(TeamMember).where(TeamMember.team_id == team_id, TeamMember.agent_id == agent_id)
    )
    member = result.scalar_one_or_none()
    if not member:
        raise HTTPException(status_code=404, detail="Member not found")

    await session.delete(member)
    await session.flush()


async def _build_team_response(
    team: AgentTeam,
    members: list[TeamMember],
    session: AsyncSession,
) -> dict[str, Any]:
    """Build team response with member details."""
    member_responses = []
    for member in members:
        result = await session.execute(select(Agent).where(Agent.id == member.agent_id))
        agent = result.scalar_one_or_none()
        if agent:
            member_responses.append({
                "agent_id": member.agent_id,
                "agent_name": agent.name,
                "role": member.role,
                "priority": member.priority,
                "config": member.config,
            })

    return {
        "id": team.id,
        "name": team.name,
        "description": team.description,
        "config": team.config,
        "owner_id": team.owner_id,
        "is_active": team.is_active,
        "members": member_responses,
        "created_at": team.created_at,
        "updated_at": team.updated_at,
    }