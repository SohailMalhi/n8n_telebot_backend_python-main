from typing import List, Literal, Optional
from pydantic import BaseModel, Field


class CreateCalendarEventArgSchema(BaseModel):
    title: str = Field(..., description="A short name or description of the event.")
    start: str = Field(..., description="Start time in ISO 8601 format (e.g., '2025-06-15T14:00:00Z').")
    end: str = Field(..., description="End time in ISO 8601 format (e.g., '2025-06-15T15:00:00Z').")
    description: str | None = Field(description="Optional. More elaborate description of the event")
    location: str | None = Field(description="Optional. Free-speech location for the event.")
    attendees_emails: Optional[List[str]] = Field(
        default_factory=list,
        description="A list of email addresses to invite as attendees."
    )


class UpdateCalendarEventArgSchema(BaseModel):
    event_id: str = Field(..., description="Required. ID of the event to update (patch). All other parameters are optional.")
    summary: str | None = Field(description="Optional. The new title (summary) of the event")
    description: str | None = Field(description="Optional. New description of the event. Will override the old one.")
    start: str | None = Field(description="Optional. New Start time in ISO 8601 format (e.g., '2025-06-15T14:00:00Z').")
    end: str | None = Field(description="Optional. New End time in ISO 8601 format (e.g., '2025-06-15T15:00:00Z').")
    location: str | None = Field(description="Optional. New free-speech location for the event.")

    attendees_emails: Optional[List[str]] = Field(
        default_factory=list,
        description="Optional. A new list of email addresses to invite as attendees, which will override the old list of attendees. To add new attendees, first retrieve an event and then build a new array which will override."
    )

class GetCalendarEventArgSchema(BaseModel):
    event_id: str = Field(..., description="ID of the event to retrieve")


class ListCalendarEventsArgSchema(BaseModel):
    start: Optional[str] = Field(description="Upper bound (exclusive) for an event's start time to filter by. Optional. The default is not to filter by start time. Must be an RFC3339 timestamp with mandatory time zone offset, for example, 2011-06-03T10:00:00-07:00, 2011-06-03T10:00:00Z.", default=None)
    end: Optional[str] = Field(description="Lower bound (exclusive) for an event's end time to filter by. Optional. The default is not to filter by end time. Must be an RFC3339 timestamp with mandatory time zone offset, for example, 2011-06-03T10:00:00-07:00, 2011-06-03T10:00:00Z.", default=None)
    search_term: str | None = Field(description="Don't use this parameter unless you ABSOLUTELY NEED to (e.g. there's too many results and you need to narrow down). Free text search terms to find events that match these terms in the fields of event resource. Be careful: this parameter works exact matches, no fuzzy or semantic search. Don't use this parameter unless you really must.", default=None)


class DeleteCalendarEventArgSchema(BaseModel):
    eventId: str = Field(..., description="ID of the calendar event to delete.")
