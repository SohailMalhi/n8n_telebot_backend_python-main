from pydantic import BaseModel, Field, HttpUrl
from typing import Optional, List, Literal, Union
from datetime import datetime


class EventDateTime(BaseModel):
    dateTime: Optional[datetime] = None
    timeZone: Optional[str] = None


class EventCreator(BaseModel):
    email: str
    self: Optional[bool] = False


class EventOrganizer(BaseModel):
    email: str
    displayName: Optional[str]
    organizer: Optional[bool] = False


class EventAttendee(BaseModel):
    email: str
    displayName: Optional[str]
    organizer: Optional[bool]
    self: Optional[bool]
    responseStatus: Optional[Literal["accepted", "declined", "tentative", "needsAction"]]


class EventReminders(BaseModel):
    useDefault: Optional[bool]


class Event(BaseModel):
    kind: Literal["calendar#event"]
    etag: str
    id: str
    status: str
    htmlLink: Optional[HttpUrl]
    created: datetime
    updated: datetime
    summary: Optional[str]
    description: Optional[str] = None
    location: Optional[str] = None
    colorId: Optional[str] = None

    # creator: Optional[EventCreator]
    # organizer: Optional[EventOrganizer]

    start: EventDateTime
    end: EventDateTime
    recurringEventId: Optional[str] = None
    # originalStartTime: Optional[EventDateTime]

    # iCalUID: Optional[str]
    # sequence: Optional[int]

    # attendees: Optional[List[EventAttendee]] = []
    # guestsCanInviteOthers: Optional[bool]
    # privateCopy: Optional[bool]
    reminders: Optional[EventReminders] = []
    eventType: Optional[str] = None

class ListCalendarEventsResponse(BaseModel):
    kind: str
    etag: str
    summary: Optional[str] = None
    description: Optional[str] = None
    updated: Optional[datetime] = None
    timeZone: Optional[str]
    accessRole: Optional[str] = None
    defaultReminders: Optional[List]
    nextPageToken: Optional[str] = None
    nextSyncToken: Optional[str] = None
    items: List[Event] = Field(default_factory=list)
