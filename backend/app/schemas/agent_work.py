from datetime import datetime
from typing import Literal
from uuid import UUID

from pydantic import BaseModel, ConfigDict

from app.schemas.agent import AgentConfig


class AgentWorkSaveRequest(BaseModel):

    model_config = ConfigDict(extra="forbid")

    config: AgentConfig

    creation_mode: Literal[
        "basic",
        "advanced",
    ] = "basic"


class AgentWorkResponse(BaseModel):

    id: UUID

    config: AgentConfig

    creation_mode: Literal[
        "basic",
        "advanced",
    ]

    created_at: datetime

    updated_at: datetime