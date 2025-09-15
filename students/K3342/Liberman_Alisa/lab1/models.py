from typing import Optional, List, TYPE_CHECKING
from sqlmodel import SQLModel, Field, Relationship
from datetime import datetime


class Hackathon(SQLModel, table=True):
    __tablename__ = "hackathons"

    id: Optional[int] = Field(default=None, primary_key=True)
    event_name: str = Field(nullable=False)
    description: Optional[str] = None
    start_date: datetime = Field(nullable=False)
    end_date: datetime = Field(nullable=False)

    tasks: List["Task"] = Relationship(
        back_populates="hackathon",
        sa_relationship_kwargs={"primaryjoin": "Hackathon.id == Task.hackathon_id"}
    )


class HackathonCreate(SQLModel):
    event_name: str
    description: Optional[str] = None
    start_date: datetime
    end_date: datetime


class HackathonRead(SQLModel):
    id: int
    event_name: str
    description: Optional[str]
    start_date: datetime
    end_date: datetime


class Submission(SQLModel, table=True):
    __tablename__ = "submissions"

    id: Optional[int] = Field(default=None, primary_key=True)
    description: Optional[str] = Field(default=None)
    file_url: str = Field(nullable=False)
    submitted_at: datetime = Field(default_factory=datetime.utcnow)
    evaluation: Optional[float] = None

    task_id: int = Field(foreign_key="tasks.id", nullable=False)
    user_id: Optional[int] = Field(default=None, foreign_key="users.id")
    team_id: Optional[int] = Field(default=None, foreign_key="teams.id")

    task: Optional["Task"] = Relationship(
        back_populates="submissions",
        sa_relationship_kwargs={"primaryjoin": "Submission.task_id == Task.id"}
    )
    user: Optional["User"] = Relationship(
        sa_relationship_kwargs={"primaryjoin": "Submission.user_id == User.id"}
    )
    team: Optional["Team"] = Relationship(
        sa_relationship_kwargs={"primaryjoin": "Submission.team_id == Team.id"}
    )


class SubmissionCreate(SQLModel):
    description: Optional[str] = None
    file_url: str
    task_id: int
    user_id: Optional[int] = None
    team_id: Optional[int] = None


class SubmissionRead(SQLModel):
    id: int
    description: Optional[str]
    file_url: str
    submitted_at: datetime
    evaluation: Optional[float]
    task_id: int
    user_id: Optional[int]
    team_id: Optional[int]


class Task(SQLModel, table=True):
    __tablename__ = "tasks"

    id: Optional[int] = Field(default=None, primary_key=True)
    title: str = Field(nullable=False)
    description: Optional[str] = None
    requirements: Optional[str] = None
    criteria: Optional[str] = None
    deadline: datetime = Field(nullable=False)

    hackathon_id: int = Field(foreign_key="hackathons.id", nullable=False)
    hackathon: Optional["Hackathon"] = Relationship(
        back_populates="tasks",
        sa_relationship_kwargs={"primaryjoin": "Task.hackathon_id == Hackathon.id"}
    )
    submissions: List["Submission"] = Relationship(
        back_populates="task",
        sa_relationship_kwargs={"primaryjoin": "Task.id == Submission.task_id"}
    )


class TaskCreate(SQLModel):
    title: str
    description: Optional[str] = None
    requirements: Optional[str] = None
    criteria: Optional[str] = None
    deadline: datetime
    hackathon_id: int


class TaskRead(SQLModel):
    id: int
    title: str
    description: Optional[str]
    requirements: Optional[str]
    criteria: Optional[str]
    deadline: datetime
    hackathon_id: int


class TeamMembership(SQLModel, table=True):
    __tablename__ = "team_memberships"

    id: Optional[int] = Field(default=None, primary_key=True)
    team_id: int = Field(foreign_key="teams.id", nullable=False)
    user_id: int = Field(foreign_key="users.id", nullable=False)
    role: str = Field(nullable=False)
    join_date: Optional[str] = Field(default=None)

    team: Optional["Team"] = Relationship(
        back_populates="members",
        sa_relationship_kwargs={"primaryjoin": "TeamMembership.team_id == Team.id"}
    )
    user: Optional["User"] = Relationship(
        back_populates="memberships",
        sa_relationship_kwargs={"primaryjoin": "TeamMembership.user_id == User.id"}
    )


class TeamMembershipCreate(SQLModel):
    team_id: int
    user_id: int
    role: str
    join_date: Optional[str] = None


class TeamMembershipRead(SQLModel):
    id: int
    team_id: int
    user: Optional["UserRead"] = None
    role: str
    join_date: Optional[str]


class Team(SQLModel, table=True):
    __tablename__ = "teams"

    id: Optional[int] = Field(default=None, primary_key=True)
    team_name: str = Field(index=True, unique=True, nullable=False)
    description: Optional[str] = None
    creator_id: int = Field(foreign_key="users.id", nullable=False)

    creator: Optional["User"] = Relationship(
        back_populates="teams_created",
        sa_relationship_kwargs={"primaryjoin": "Team.creator_id == User.id"}
    )
    members: List["TeamMembership"] = Relationship(
        back_populates="team",
        sa_relationship_kwargs={"primaryjoin": "Team.id == TeamMembership.team_id"}
    )


class TeamCreate(SQLModel):
    team_name: str
    description: Optional[str] = None


class TeamRead(SQLModel):
    id: int
    team_name: str
    description: Optional[str]
    creator: Optional["UserRead"] = None
    members: List[TeamMembershipRead] = []


class User(SQLModel, table=True):
    __tablename__ = "users"

    id: Optional[int] = Field(default=None, primary_key=True)
    username: str = Field(index=True, unique=True, nullable=False)
    hashed_password: str = Field(nullable=False)
    email: str = Field(index=True, unique=True, nullable=False)
    bio: Optional[str] = None

    teams_created: List["Team"] = Relationship(back_populates="creator")
    memberships: List["TeamMembership"] = Relationship(back_populates="user")
    submissions: List["Submission"] = Relationship(back_populates="user")


class UserCreate(SQLModel):
    username: str
    password: str
    email: str
    bio: Optional[str] = None


class UserLogin(SQLModel):
    username: str
    password: str


class UserRead(SQLModel):
    id: int
    username: str
    email: str
    bio: Optional[str] = None


class UserUpdatePassword(SQLModel):
    old_password: str
    new_password: str


class UserUpdate(SQLModel):
    username: Optional[str] = None
    email: Optional[str] = None
    bio: Optional[str] = None
