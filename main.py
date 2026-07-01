from fastapi import FastAPI, Query
from fastapi.middleware.cors import CORSMiddleware

from .config import settings
from .models import (
    SendOtpRequest,
    SendOtpResponse,
    VerifyOtpRequest,
    VerifyOtpResponse,
    PlaceSuggestion,
    PlaceDetails,
)
from . import otp, places

app = FastAPI(title="Saarthi API")

app.add_middleware(
    CORSMiddleware,
    allow_origins=settings.cors_origins,
    allow_methods=["*"],
    allow_headers=["*"],
)


@app.post("/auth/send-otp", response_model=SendOtpResponse)
def send_otp(body: SendOtpRequest):
    otp.send_otp(body.name, body.phone)
    return SendOtpResponse(status="sent", phone=body.phone)


@app.post("/auth/verify-otp", response_model=VerifyOtpResponse)
def verify_otp(body: VerifyOtpRequest):
    name = otp.verify_otp(body.phone, body.code)
    return VerifyOtpResponse(status="verified", name=name)


@app.get("/places/autocomplete", response_model=list[PlaceSuggestion])
async def autocomplete(
    q: str = Query(..., min_length=1),
    lat: float | None = None,
    lng: float | None = None,
):
    return await places.autocomplete(q, lat, lng)


@app.get("/places/{place_id}", response_model=PlaceDetails)
async def place_details(place_id: str):
    return await places.place_details(place_id)


@app.get("/health")
def health():
    return {"status": "ok"}
