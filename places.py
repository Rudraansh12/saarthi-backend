import httpx
from fastapi import HTTPException

from .config import settings
from .models import PlaceSuggestion, PlaceDetails

AUTOCOMPLETE_URL = "https://maps.googleapis.com/maps/api/place/autocomplete/json"
DETAILS_URL = "https://maps.googleapis.com/maps/api/place/details/json"


async def autocomplete(query: str, lat: float | None, lng: float | None) -> list[PlaceSuggestion]:
    params = {
        "input": query,
        "key": settings.google_places_api_key,
        "components": "country:in",
    }
    if lat is not None and lng is not None:
        params["location"] = f"{lat},{lng}"
        params["radius"] = "50000"

    async with httpx.AsyncClient() as client:
        resp = await client.get(AUTOCOMPLETE_URL, params=params)

    data = resp.json()
    if data.get("status") not in ("OK", "ZERO_RESULTS"):
        raise HTTPException(status_code=502, detail=f"Places lookup failed: {data.get('status')}")

    suggestions = []
    for item in data.get("predictions", []):
        structured = item.get("structured_formatting", {})
        suggestions.append(
            PlaceSuggestion(
                description=item["description"],
                place_id=item["place_id"],
                main_text=structured.get("main_text", item["description"]),
                secondary_text=structured.get("secondary_text"),
            )
        )
    return suggestions


async def place_details(place_id: str) -> PlaceDetails:
    params = {
        "place_id": place_id,
        "key": settings.google_places_api_key,
        "fields": "formatted_address,geometry",
    }

    async with httpx.AsyncClient() as client:
        resp = await client.get(DETAILS_URL, params=params)

    data = resp.json()
    if data.get("status") != "OK":
        raise HTTPException(status_code=502, detail=f"Place details failed: {data.get('status')}")

    result = data["result"]
    location = result["geometry"]["location"]
    return PlaceDetails(
        place_id=place_id,
        formatted_address=result["formatted_address"],
        lat=location["lat"],
        lng=location["lng"],
    )
