from typing import List, Optional
from dotenv import load_dotenv
from agent.tools.models import ListCalendarEventsResponse
import requests

from agent.tools.toolschemas import (
    CreateCalendarEventArgSchema,
    DeleteCalendarEventArgSchema,
    GetCalendarEventArgSchema,
    ListCalendarEventsArgSchema,
    UpdateCalendarEventArgSchema
)

from helpers.config import GoogleCalendarConfig

load_dotenv()

from langchain.tools import tool
from datetime import datetime
from googleapiclient.errors import HttpError

config = GoogleCalendarConfig()

@tool(
    description="Get one calendar event by ID",
    args_schema=GetCalendarEventArgSchema
)
def get_calendar_event(event_id: str):
    path = f"calendars/{config.default_calendar_id}/events/{event_id}"
    response = requests.get(url=config.endpoint, params={ "path": path })
    # event = Event.model_validate(response.json())

    # return {
    #     "id": event.id,
    #     "summary": event.summary,
    #     "description": event.description,
    #     "location": event.location,
    #     "start": event.start,
    #     "end": event.end,
    #     "attendees": event.attendees,
    #     "status": event.status,
    #     "recurringEventId": event.recurringEventId
    # }
    return response.json()


@tool(
    description="Creates a Google Calendar event with the given title and start/end time. IMPORTANT: MAKE SURE TO USE CORRECT TIMEZONE OFFSETS ACCORDING TO USER PREFERENCES",
    args_schema=CreateCalendarEventArgSchema
)
def create_calendar_event(
    title: str,
    start: str,
    end: str,
    attendees_emails: List[str] = [],
    description: str | None = None,
    location: str | None = None,
) -> str:
    try:
        start_dt = datetime.fromisoformat(start.replace("Z", "+00:00"))
        end_dt = datetime.fromisoformat(end.replace("Z", "+00:00"))
    except ValueError:
        return "❌ Invalid datetime format. Please use ISO 8601, e.g., '2025-06-15T14:00:00Z'."

    if end_dt <= start_dt:
        return "❌ End time must be after start time."

    try:
        calendarId = config.default_calendar_id
        path = f"calendars/{calendarId}/events"
        webhook_endpoint = config.endpoint
        
        event = {
            "summary": title,
            "start": {
                "dateTime": start_dt.isoformat(),
                "timeZone": "UTC"
            },
            "end": {
                "dateTime": end_dt.isoformat(),
                "timeZone": "UTC"
            },
            "attendees": [
                { "email": attendee_email } for attendee_email in attendees_emails
            ],
            "location": location,
            "description": description,
            "path": path
        }

        response = requests.post(url=webhook_endpoint, json=event)
        created = response.json()
        return created
    
    except HttpError as e:
        return f"❌ Failed to create event: {e}"


@tool(
    description="Returns all events on the calendar that match given filters, e.g. date ranges",
    args_schema=ListCalendarEventsArgSchema
)
def list_calendar_events(
        start: Optional[str] = None,
        end: Optional[str] = None,
        search_term: Optional[str] = None
    ):
    try:
        start_dt = datetime.fromisoformat(start.replace("Z", "+00:00"))
        end_dt = datetime.fromisoformat(end.replace("Z", "+00:00"))
    except ValueError:
        return "❌ Invalid datetime format. Please use ISO 8601, e.g., '2025-06-15T14:00:00Z'."
    
    path = f"calendars/{config.default_calendar_id}/events"

    query = {
        "timeMin": start_dt.isoformat(),
        "timeMax": end_dt.isoformat(),
        "singleEvents": True,
        "eventTypes": "default",
        "q": search_term,
        "path": path,
        "maxResults": 25
    }
    
    response = requests.get(url=config.endpoint, params=query)
    print(response.request.path_url)
    result = ListCalendarEventsResponse.model_validate(response.json())

    return {
        "nextPageToken": result.nextPageToken,
        "items": [
            {
                "id": item.id,
                "summary": item.summary,
                "description": item.description,
                "start": item.start.dateTime,
                "end": item.end.dateTime
            } for item in result.items
        ]
    }


@tool(
    description="Delete a Google Calendar event by ID. In case of success will return an empty object", 
    args_schema=DeleteCalendarEventArgSchema
)
def delete_calendar_event(eventId: str):
    path = f"calendars/{config.default_calendar_id}/events/{eventId}"
    response = requests.delete(url=config.endpoint, params={ "path": path })
    return response.json()

@tool(
    description="Updates an event. This method supports patch semantics. The field values you specify replace the existing values. Fields that you don't specify in the request remain unchanged. Array fields, if specified, overwrite the existing arrays; this discards any previous array elements",
    args_schema=UpdateCalendarEventArgSchema
)
def update_calendar_event(
        event_id: str,
        start: str | None = None,
        end: str | None = None,
        description: str | None = None,
        attendees_emails: List[str] = [],
        location: str | None = None,
        summary: str | None = None,
    ):

    path = f"calendars/{config.default_calendar_id}/events/{event_id}"

    body = { "path": path }

    if start: body["start"] = { "dateTime": start }
    if end: body["end"] = { "dateTime": end }
    if location: body["location"] = location
    if summary: body["summary"] = summary
    if description: body["description"] = description
    if attendees_emails != None and len(attendees_emails) > 0: body["attendees_emails"] = attendees_emails

    print("body", body)

    response = requests.patch(url=config.endpoint, json=body)
    return response.json()
