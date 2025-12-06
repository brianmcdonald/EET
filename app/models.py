"""Pydantic models for Emergency Event Tracking"""

from pydantic import BaseModel, EmailStr, Field
from typing import List, Optional
from datetime import date


class Location(BaseModel):
    lat: float
    lon: float


class Movement(BaseModel):
    id: str
    from_: Location = Field(..., alias="from")
    to: Location
    individuals: int

    class Config:
        populate_by_name = True
        extra = "forbid"


class EmergencyEvent(BaseModel):
    id: str
    country: str
    email: EmailStr
    eventStart: date
    eventEnd: date
    eventType: str
    trigger: str
    priorityNeed1: Optional[str] = None
    priorityNeed2: Optional[str] = None
    priorityNeed3: Optional[str] = None
    narrativeSummary: Optional[str] = None
    movements: List[Movement]


class EmergencyEventCreate(BaseModel):
    country: str
    email: EmailStr
    eventStart: date
    eventEnd: date
    eventType: str
    trigger: str
    priorityNeed1: Optional[str] = None
    priorityNeed2: Optional[str] = None
    priorityNeed3: Optional[str] = None
    narrativeSummary: Optional[str] = None
    movements: List[Movement]

    class Config:
        populate_by_name = True
