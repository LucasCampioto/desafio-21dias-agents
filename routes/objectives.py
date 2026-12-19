from fastapi import APIRouter, Depends, HTTPException

from config import verify_api_key
from schemas.objectives import (
    ObjectiveCharacterRequest,
    ObjectiveCharacterResponse,
    ObjectiveIntakeRequest,
    ObjectiveIntakeResponse,
    ObjectivePlanRequest,
    ObjectivePlanResponse,
    ObjectiveRealignRequest,
    ObjectiveRealignResponse,
    ObjectiveStepGuideRequest,
    ObjectiveStepGuideResponse,
)
from services.objective_coach import (
    generate_objective_character,
    generate_objective_intake,
    generate_objective_plan,
    generate_objective_realign,
    generate_objective_step_guide,
)

router = APIRouter(prefix="/objectives", tags=["objectives"])


@router.post("/intake", response_model=ObjectiveIntakeResponse)
async def objective_intake(body: ObjectiveIntakeRequest, _: str = Depends(verify_api_key)):
    try:
        return generate_objective_intake(body)
    except Exception as exc:
        raise HTTPException(status_code=500, detail=f"Objective intake error: {exc}") from exc


@router.post("/plan", response_model=ObjectivePlanResponse)
async def objective_plan(body: ObjectivePlanRequest, _: str = Depends(verify_api_key)):
    try:
        return generate_objective_plan(body)
    except Exception as exc:
        raise HTTPException(status_code=500, detail=f"Objective plan error: {exc}") from exc


@router.post("/step-guide", response_model=ObjectiveStepGuideResponse)
async def objective_step_guide(body: ObjectiveStepGuideRequest, _: str = Depends(verify_api_key)):
    try:
        return generate_objective_step_guide(body)
    except Exception as exc:
        raise HTTPException(status_code=500, detail=f"Objective step guide error: {exc}") from exc


@router.post("/realign", response_model=ObjectiveRealignResponse)
async def objective_realign(body: ObjectiveRealignRequest, _: str = Depends(verify_api_key)):
    try:
        return generate_objective_realign(body)
    except Exception as exc:
        raise HTTPException(status_code=500, detail=f"Objective realign error: {exc}") from exc


@router.post("/character", response_model=ObjectiveCharacterResponse)
async def objective_character(body: ObjectiveCharacterRequest, _: str = Depends(verify_api_key)):
    try:
        return generate_objective_character(body)
    except Exception as exc:
        raise HTTPException(status_code=500, detail=f"Objective character error: {exc}") from exc
