from pydantic import BaseModel, Field


class SendOtpRequest(BaseModel):
    name: str = Field(..., min_length=1)
    phone: str = Field(..., pattern=r"^\d{10}$")


class SendOtpResponse(BaseModel):
    status: str
    phone: str


class VerifyOtpRequest(BaseModel):
    phone: str = Field(..., pattern=r"^\d{10}$")
    code: str = Field(..., min_length=4, max_length=6)


class VerifyOtpResponse(BaseModel):
    status: str
    name: str | None = None


class PlaceSuggestion(BaseModel):
    description: str
    place_id: str
    main_text: str
    secondary_text: str | None = None


class PlaceDetails(BaseModel):
    place_id: str
    formatted_address: str
    lat: float
    lng: float
