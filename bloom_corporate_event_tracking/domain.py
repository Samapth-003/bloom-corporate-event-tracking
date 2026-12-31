from datetime import datetime, timezone

from pydantic import AwareDatetime, Field, field_validator

from .runtime import IST, BaseRecord, Short


class Record(BaseRecord):
    event_at: AwareDatetime
    kind: Short
    title: str = Field(min_length=1, max_length=240)
    detail: str = Field(min_length=1)

    @field_validator("event_at", mode="before")
    @classmethod
    def event_time(cls, value):
        return datetime.fromisoformat(value) if isinstance(value, str) else value

    @field_validator("event_at")
    @classmethod
    def event_utc(cls, value):
        return value.astimezone(timezone.utc)


def analyze(rows):
    calendar = {}
    for r in sorted(rows, key=lambda x: x.event_at):
        day = r.event_at.astimezone(IST).date().isoformat()
        calendar.setdefault(day, []).append(
            dict(uid=r.uid, entity=r.entity, kind=r.kind)
        )
    return calendar
