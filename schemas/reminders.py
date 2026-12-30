from typing import Literal

from pydantic import BaseModel, Field


class ReminderMessagesRequest(BaseModel):
    userId: str = Field(..., min_length=1)
    taskTitle: str = Field(..., min_length=1, max_length=160)
    kind: Literal["do", "avoid"] = "do"
    notes: str = Field(default="", max_length=500)
    taskTime: str | None = Field(default=None, max_length=5)
    date: str = Field(..., min_length=10, max_length=10)
    weekday: str = Field(default="", max_length=20)
    slots: list[str] = Field(..., min_length=1, max_length=24)
    objectiveTitle: str = Field(default="", max_length=120)
    objectiveGoal: str = Field(default="", max_length=1000)
    characterSummary: str = Field(default="", max_length=320)
    traits: list[str] = Field(default_factory=list, max_length=6)
    guidance: str = Field(default="", max_length=300)
    streak: int = Field(default=0, ge=0)
    taskDoneDaysLast7: int = Field(default=0, ge=0, le=7)


class ReminderMessagesResponse(BaseModel):
    messages: list[str] = Field(..., min_length=1, max_length=24)
