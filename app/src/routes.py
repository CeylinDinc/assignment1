from fastapi import APIRouter, HTTPException
from fastapi.encoders import jsonable_encoder
from typing import List
from .models import Event
from .file_storage import EventFileManager
from .event_analyzer import EventAnalyzer


file_manager = EventFileManager()

router = APIRouter()


@router.get("/events", response_model=List[Event])
async def get_all_events():
    return file_manager.read_events_from_file()

@router.get("/events/filter", response_model=List[Event])
async def get_events_by_filter(date: str = None, organizer: str = None, status: str = None, event_type: str = None):
      events = file_manager.read_events_from_file()

    
      if not any([date, organizer, status, event_type]):
        raise HTTPException(status_code=400, detail="At least one filtering parameter required")

      filtered = events

      if date is not None:
        filtered = [e for e in filtered if e.get("date") == date]

      if organizer is not None:
        def org(ev):
            return (ev.get("organizer") or {})
        filtered = [
            e for e in filtered
            if org(e).get("email") == organizer or org(e).get("name") == organizer
        ]

      if status is not None:
        filtered = [e for e in filtered if e.get("status") == status]

      if event_type is not None:
        filtered = [e for e in filtered if e.get("type") == event_type]

      return filtered

@router.get("/events/{event_id}", response_model=Event)
async def get_event_by_id(event_id: int):
    events = file_manager.read_events_from_file()

    for event in events:
        if event['id'] == event_id:
            return event
    raise HTTPException(status_code=404, detail="Event not found")


@router.post("/events", response_model=Event)
async def create_event(event: Event):
    #read existing records from file
    events = file_manager.read_events_from_file()
      # ID cant be empty
    if event.id is None:
        raise HTTPException(status_code=400, detail="Event ID cannot be empty")

    # do we have identical id
    if any(e.get("id") == event.id for e in events):
        raise HTTPException(status_code=400, detail="Event ID already exists")

    events.append(event.model_dump())  # Convert Event object to dictionary before appending

    file_manager.write_events_to_file(events)
    return event

@router.put("/events/{event_id}", response_model=Event)
async def update_event(event_id: int, event: Event):
    events = file_manager.read_events_from_file()
    for i, e in enumerate(events):
        if e.get("id") == event_id:
            updated = event.model_dump()          # Pydantic v2
            updated["id"] = event_id              # URL'deki id sabit
            events[i] = updated
            file_manager.write_events_to_file(events)
            return updated
  
    raise HTTPException(status_code=404, detail="Event not found")


@router.delete("/events/{event_id}")
async def delete_event(event_id: int):
    events = file_manager.read_events_from_file()
    new_events = [e for e in events if e.get("id") != event_id]
    if len(new_events) == len(events):
        raise HTTPException(status_code=404, detail="Event not found")
    file_manager.write_events_to_file(new_events)
    return {"message": "Event deleted successfully"}

@router.get("/events/joiners/multiple-meetings")
async def get_joiners_multiple_meetings():
 events = file_manager.read_events_from_file()
 analyzer = EventAnalyzer(events)
 result = analyzer.get_joiners_multiple_meetings()

 if not result:
        return {"message": "No joiners attending at least 2 meetings"}

 return result