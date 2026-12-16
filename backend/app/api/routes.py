import os
from secrets import compare_digest
from typing import Annotated
from uuid import UUID

from fastapi import APIRouter, Body, Depends, HTTPException, Query, Request, Response, Security
from fastapi.security import APIKeyHeader

from app.models.domain import Activity, Enquiry, Lead, Message
from app.repositories.store import Repository
from app.schemas.intake import Instagram, Website
from app.services.intake import Receipt, ingest

header = APIKeyHeader(name="X-API-Key", auto_error=False)


def authenticate(key: str | None = Security(header)) -> None:
    expected = os.getenv("LEADPILOT_API_KEY", "")
    if len(expected) < 32 or expected == "replace_me":
        raise HTTPException(503, "Configure a development key")
    if not key or not compare_digest(key.encode(), expected.encode()):
        raise HTTPException(401, "Invalid development key")


router = APIRouter(prefix="/api/v1", dependencies=[Depends(authenticate)])


def repository(request: Request) -> Repository:
    return request.app.state.repository


Store = Annotated[Repository, Depends(repository)]


class Detail(Lead):
    messages: list[Message]


def deliver(repo: Repository, enquiry: Enquiry, response: Response) -> Receipt:
    result = ingest(repo, enquiry)
    response.status_code = 200 if result.duplicate else 201
    return result


@router.post("/webhooks/instagram", status_code=201, responses={200: {"model": Receipt}, 409: {}})
def instagram(repo: Store, response: Response, body: Instagram = Body(examples=[{"message_id":"ig-001","sender_id":"demo-42","display_name":"  Demo   One ","email":"One@Example.com","text":"  Need a CRM demo.  ","timestamp":"2026-12-16T11:00:00+05:30"}])) -> Receipt:
    return deliver(repo, body.enquiry(), response)


@router.post("/webhooks/website", status_code=201, responses={200: {"model": Receipt}, 409: {}})
def website(repo: Store, response: Response, body: Website = Body(examples=[{"submission_id":"web-001","name":"Demo Two","phone":"98765 43210","message":"Website enquiry"}])) -> Receipt:
    return deliver(repo, body.enquiry(), response)


@router.get("/leads")
def leads(repo: Store, limit: int = Query(50, ge=1, le=100), offset: int = Query(0, ge=0)) -> list[Lead]:
    with repo.transaction() as tx:
        return tx.find(Lead, limit=limit, offset=offset)


@router.get("/leads/{lead_id}")
def detail(repo: Store, lead_id: UUID) -> Detail:
    with repo.transaction() as tx:
        rows = tx.find(Lead, id=lead_id)
        if not rows:
            raise HTTPException(404, "Lead not found")
        return Detail(**rows[0].model_dump(), messages=tx.find(Message, lead_id=lead_id))


@router.get("/leads/{lead_id}/activities")
def activities(repo: Store, lead_id: UUID) -> list[Activity]:
    with repo.transaction() as tx:
        if not tx.find(Lead, id=lead_id):
            raise HTTPException(404, "Lead not found")
        return tx.find(Activity, lead_id=lead_id)
