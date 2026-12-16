import re
from typing import Annotated

from pydantic import BeforeValidator, Field, StrictBool, field_validator

from app.models.domain import Contact, Enquiry, Instant, Model, Source


def clean(value: object) -> str:
    if not isinstance(value, str) or "\0" in value or not value.strip():
        raise ValueError("Expected non-empty text")
    return value.strip()


def normalize_email(value: object) -> str:
    address = clean(value).lower()
    if not re.fullmatch(r"[a-z0-9_+%-]+(?:\.[a-z0-9_+%-]+)*@[a-z0-9-]+(?:\.[a-z0-9-]+)*\.[a-z]{2,}", address):
        raise ValueError("Invalid email")
    return address


def normalize_phone(value: object) -> str:
    number = re.sub(r"[ ()\-]", "", clean(value))
    if re.fullmatch(r"[6-9][0-9]{9}", number):
        number = "+91" + number
    if not re.fullmatch(r"\+[1-9][0-9]{7,14}", number):
        raise ValueError("Use international format")
    if number.startswith("+91") and not re.fullmatch(r"\+91[6-9][0-9]{9}", number):
        raise ValueError("Invalid Indian mobile")
    return number


Identifier = Annotated[str, BeforeValidator(clean), Field(max_length=160)]
Name = Annotated[str, BeforeValidator(lambda v: " ".join(clean(v).split())), Field(max_length=150)]
Body = Annotated[str, Field(max_length=8000)]


class Payload(Model):
    email: Annotated[str, BeforeValidator(normalize_email), Field(max_length=254)] | None = None
    phone: Annotated[str, BeforeValidator(normalize_phone)] | None = None
    opt_out: StrictBool = False

    @field_validator("text", "message", check_fields=False)
    @classmethod
    def nonblank(cls, value: str) -> str:
        clean(value)
        return value

    @field_validator("timestamp", "submitted_at", mode="before", check_fields=False)
    @classmethod
    def iso_time(cls, value: object) -> object:
        if value is not None and (not isinstance(value, str) or "T" not in value):
            raise ValueError("Expected ISO timestamp")
        return value

    def canonical(self, source: Source, event: str, external: str | None,
                  name: str | None, body: str, sent: Instant | None) -> Enquiry:
        return Enquiry(source=source, event_id=event, external_id=external,
                       contact=Contact(name=name, email=self.email, phone=self.phone),
                       content=body, sent_at=sent,
                       opt_out=self.opt_out or body.strip().lower() in {"stop", "unsubscribe", "opt out"})


class Instagram(Payload):
    message_id: Identifier
    sender_id: Identifier
    display_name: Name | None = None
    text: Body
    timestamp: Instant | None = None

    def enquiry(self) -> Enquiry:
        return self.canonical(Source.INSTAGRAM, self.message_id, self.sender_id,
                              self.display_name, self.text, self.timestamp)


class Website(Payload):
    submission_id: Identifier
    customer_id: Identifier | None = None
    name: Name | None = None
    message: Body
    submitted_at: Instant | None = None

    def enquiry(self) -> Enquiry:
        return self.canonical(Source.WEBSITE, self.submission_id, self.customer_id,
                              self.name, self.message, self.submitted_at)
