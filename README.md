# Saarthi backend

FastAPI service that powers the Saarthi login flow (OTP) and location
autocomplete, matching the frontend prototype you already have.

## Setup

```bash
cd saarthi-backend
python -m venv venv
source venv/bin/activate      # Windows: venv\Scripts\activate
pip install -r requirements.txt
cp .env.example .env          # then fill in the real values below
uvicorn app.main:app --reload
```

The API runs at `http://localhost:8000`. Interactive docs at
`http://localhost:8000/docs`.

## Getting the credentials

**Twilio Verify** (OTP, no need to build your own SMS code logic)
1. Create a free account at twilio.com
2. Under Verify, create a new Service — copy its SID into
   `TWILIO_VERIFY_SERVICE_SID`
3. Copy your Account SID and Auth Token from the Twilio console into
   `TWILIO_ACCOUNT_SID` and `TWILIO_AUTH_TOKEN`
4. Trial accounts can only text verified numbers — add your test
   number under Verified Caller IDs while developing

**Google Places API**
1. In Google Cloud Console, enable "Places API"
2. Create an API key, restrict it to Places API and your domain/IP
3. Put it in `GOOGLE_PLACES_API_KEY`
4. Billing must be enabled on the project — Google gives a monthly
   free credit that comfortably covers development and small apps

## Endpoints

| Method | Path                     | Purpose                                  |
|--------|--------------------------|-------------------------------------------|
| POST   | `/auth/send-otp`         | body: `{name, phone}` → sends SMS code    |
| POST   | `/auth/verify-otp`       | body: `{phone, code}` → returns `{name}`  |
| GET    | `/places/autocomplete`   | `?q=hauz&lat=..&lng=..` → suggestions     |
| GET    | `/places/{place_id}`     | → formatted address + lat/lng             |

`lat`/`lng` on autocomplete are optional but bias results toward the
user's current location — pass the browser's geolocation coordinates
if you have them.

## Wiring it to the frontend

Replace the two places in the prototype that currently fake behavior:

1. **Send OTP button** — call `POST /auth/send-otp`, then move to the
   OTP screen on a 200 response instead of always succeeding.
2. **Verify button** — call `POST /auth/verify-otp`. Use the returned
   `name` for the "Namaste, {name}" greeting instead of storing it
   client-side (the phone number is now the source of truth, not a
   value the browser can spoof).
3. **Pickup/destination fields** — on each keystroke (debounced ~300ms),
   call `GET /places/autocomplete?q=...` and render `main_text` /
   `secondary_text` in the dropdown. When a suggestion is clicked, you
   can optionally call `GET /places/{place_id}` to get exact
   coordinates for routing/fare calculation later.

## Notes on the OTP name store

Twilio Verify only stores the phone number and code — it doesn't know
the person's name. This service keeps a small in-memory dict mapping
phone → name between "send" and "verify" calls so it can hand the name
back to you on success. For production, swap `_pending_names` in
`app/otp.py` for Redis (with a short TTL) or a real users table, since
an in-memory dict won't survive a server restart or work across
multiple server instances.
