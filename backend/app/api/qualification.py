import os
from uuid import UUID

from fastapi import APIRouter, Depends, HTTPException, Query

from app.agents.extraction import Gemini
from app.api.routes import Store, authenticate
from app.models.domain import HumanReview
from app.services.context import snapshot
from app.schemas.qualification import Run, Score
from app.workflows.qualification import Stale, qualify

router = APIRouter(prefix="/api/v1", dependencies=[Depends(authenticate)])


def provider() -> Gemini:
    if not os.getenv("GEMINI_API_KEY"):
        raise HTTPException(503, "Gemini is not configured")
    return Gemini()


@router.post("/leads/{lead_id}/qualify")
def trigger(repo: Store, lead_id: UUID, agent: Gemini = Depends(provider)) -> Run:
    try:
        return qualify(repo, lead_id, agent)
    except LookupError:
        raise HTTPException(404, "Lead or conversation missing") from None
    except Stale:
        raise HTTPException(409, "Conversation changed, retry qualification") from None


@router.get("/leads/{lead_id}/qualification")
def current(repo: Store, lead_id: UUID) -> Run:
    with repo.transaction() as tx:
        try:
            state = snapshot(tx, lead_id)
        except LookupError:
            raise HTTPException(404, "Unknown conversation") from None
        if not state["cached"]:
            raise HTTPException(404, "Current conversation not yet qualified")
        return state["cached"]


@router.get("/leads/{lead_id}/score")
def breakdown(repo: Store, lead_id: UUID) -> Score | None:
    return current(repo, lead_id).score


@router.get("/leads/{lead_id}/routing")
def recommendation(repo: Store, lead_id: UUID) -> dict:
    return current(repo, lead_id).data.model_dump(include={"route", "reason", "questions", "missing"})


@router.get("/human-reviews")
def reviews(repo: Store, limit: int = Query(50, ge=1, le=100), offset: int = Query(0, ge=0)) -> list[HumanReview]:
    with repo.transaction() as tx:
        return tx.find(HumanReview, limit=limit, offset=offset)
