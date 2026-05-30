from pydantic import BaseModel, Field


class Node(BaseModel):
    name: str
    ip: str | None = None
    lat: float
    lng: float
    type: str
    provider: str
    country: str
    city: str | None = None
    asn: str | None = None
    ports: list[int] = Field(default_factory=list)


class Connection(BaseModel):
    source: str
    target: str
    intensity: float = 0.5
    category: str = "backbone"


class LookupRequest(BaseModel):
    query: str = Field(min_length=1, max_length=253)


class LookupResponse(BaseModel):
    query: str
    ip: str
    domain: str | None = None
    country: str | None = None
    city: str | None = None
    latitude: float | None = None
    longitude: float | None = None
    provider: str | None = None
    asn: str | None = None
