import os
import time
import uuid

import httpx

BASE_URL = "http://localhost:8080/api/v1"
PASSWORD = os.environ["KVYT_PASSWORD"]


def new_user():
    email = f"qa-{uuid.uuid4().hex[:12]}@kvyt.local"
    client = httpx.Client(base_url=BASE_URL, timeout=10)

    r = client.post(
        "/auth/register",
        json={"email": email, "password": PASSWORD, "full_name": "QA Tester"},
    )
    assert r.status_code == 201, r.text
    user = r.json()

    r = client.post("/auth/login", json={"email": email, "password": PASSWORD})
    assert r.status_code == 200, r.text
    client.headers["Authorization"] = "Bearer " + r.json()["access_token"]
    return client, user


def _is_upcoming(session):
    now = time.strftime("%Y-%m-%dT%H:%M:%S", time.gmtime())  # зараз, UTC
    return session["starts_at"][:19] > now  # перші 19 символів: дата й час без "Z"


def find_available_seat(client):
    events = client.get("/events", params={"limit": 100}).json()["items"]
    for event in events:
        sessions = client.get(f"/events/{event['id']}/sessions").json()
        for session in sessions:
            if not _is_upcoming(session):  # минулий сеанс дає 409 session_not_bookable
                continue
            seats = client.get(f"/sessions/{session['id']}/seats").json()["seats"]
            for seat in seats:
                if seat["state"] == "available":
                    return session["id"], seat
    raise AssertionError("У жодній події немає вільного місця")


def cancel_quietly(client, booking_ids):
    for booking_id in booking_ids:
        try:
            client.post(f"/bookings/{booking_id}/cancel")
        except httpx.HTTPError:
            pass
