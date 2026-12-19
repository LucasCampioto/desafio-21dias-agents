from typing import Literal

from pydantic import BaseModel, Field


class ObjectiveAnswer(BaseModel):
    id: str = Field(..., min_length=1, max_length=80)
    question: str = Field(..., min_length=1, max_length=360)
    answer: str = Field(..., min_length=1, max_length=1500)


class ObjectivePlanStep(BaseModel):
    id: str = Field(..., min_length=1, max_length=80)
    title: str = Field(..., min_length=1, max_length=120)
    detail: str = Field(default="", max_length=260)
    guide: str = Field(default="", max_length=1600)
    done: bool = False


class ObjectiveStepGuideRequest(BaseModel):
    userId: str = Field(..., min_length=1)
    goal: str = Field(..., min_length=3, max_length=1000)
    objectiveTitle: str = Field(default="", max_length=120)
    answers: list[ObjectiveAnswer] = Field(default_factory=list, max_length=8)
    step: ObjectivePlanStep


class ObjectiveStepGuideResponse(BaseModel):
    guide: str = Field(..., min_length=40, max_length=1600)


class ObjectiveIntakeRequest(BaseModel):
    userId: str = Field(..., min_length=1)
    goal: str = Field(..., min_length=3, max_length=1000)


class ObjectiveIntakeResponse(BaseModel):
    summary: str = Field(..., min_length=1, max_length=320)
    questions: list[str] = Field(..., min_length=5, max_length=8)


class ObjectivePlanRequest(BaseModel):
    userId: str = Field(..., min_length=1)
    goal: str = Field(..., min_length=3, max_length=1000)
    answers: list[ObjectiveAnswer] = Field(..., min_length=4, max_length=8)


class ObjectivePlanResponse(BaseModel):
    title: str = Field(..., min_length=1, max_length=120)
    targetDescription: str = Field(..., min_length=1, max_length=300)
    currentContext: str = Field(default="", max_length=400)
    baselineValue: str = Field(default="", max_length=120)
    targetValue: str = Field(default="", max_length=120)
    deadline: str = Field(default="", max_length=40)
    strategySummary: str = Field(..., min_length=1, max_length=320)
    summary: str = Field(..., min_length=1, max_length=320)
    alignmentMessage: str = Field(..., min_length=1, max_length=320)
    nextAction: str = Field(..., min_length=1, max_length=220)
    plan: list[ObjectivePlanStep] = Field(..., min_length=3, max_length=6)


class ObjectiveEventItem(BaseModel):
    type: str = Field(..., min_length=1, max_length=80)
    title: str = Field(default="", max_length=120)
    note: str = Field(default="", max_length=600)
    status: str | None = Field(default=None, max_length=40)
    createdAt: str | None = None


class CharacterTrait(BaseModel):
    id: str = Field(..., min_length=1, max_length=80)
    title: str = Field(..., min_length=1, max_length=60)
    detail: str = Field(default="", max_length=200)


class CharacterHabit(BaseModel):
    id: str = Field(..., min_length=1, max_length=80)
    text: str = Field(..., min_length=1, max_length=160)
    kind: Literal["do", "avoid"] = "do"
    traitId: str = Field(default="", max_length=80)


class ObjectiveCharacterRequest(BaseModel):
    userId: str = Field(..., min_length=1)
    goal: str = Field(..., min_length=3, max_length=1000)
    objectiveTitle: str = Field(default="", max_length=120)
    targetDescription: str = Field(default="", max_length=300)
    answers: list[ObjectiveAnswer] = Field(default_factory=list, max_length=8)


class ObjectiveCharacterResponse(BaseModel):
    summary: str = Field(..., min_length=1, max_length=320)
    traits: list[CharacterTrait] = Field(..., min_length=3, max_length=6)
    habits: list[CharacterHabit] = Field(..., min_length=3, max_length=8)


class ObjectiveSnapshot(BaseModel):
    title: str = Field(..., min_length=1, max_length=120)
    goal: str = Field(..., min_length=1, max_length=1000)
    targetDescription: str = Field(default="", max_length=300)
    strategySummary: str = Field(default="", max_length=320)
    nextAction: str = Field(default="", max_length=220)
    alignmentMessage: str = Field(default="", max_length=320)
    lastStatus: str | None = Field(default=None, max_length=40)
    plan: list[ObjectivePlanStep] = Field(default_factory=list)
    characterSummary: str = Field(default="", max_length=320)


class ObjectiveRealignCheckIn(BaseModel):
    status: str = Field(..., min_length=1, max_length=40)
    note: str = Field(default="", max_length=600)


class ObjectiveRealignRequest(BaseModel):
    userId: str = Field(..., min_length=1)
    objective: ObjectiveSnapshot
    recentEvents: list[ObjectiveEventItem] = Field(default_factory=list, max_length=12)
    checkIn: ObjectiveRealignCheckIn


class ObjectiveRealignResponse(BaseModel):
    summary: str = Field(..., min_length=1, max_length=320)
    alignmentMessage: str = Field(..., min_length=1, max_length=320)
    nextAction: str = Field(..., min_length=1, max_length=220)
    riskFlags: list[str] = Field(default_factory=list, max_length=4)
