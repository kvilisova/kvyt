
BASE_URL = "http://localhost:8080/api/v1"


from helpers import cancel_quietly, find_available_seat, new_user


def seat_state(client, session_id, seat_id):
    seats = client.get(f"/sessions/{session_id}/seats").json()["seats"]
    return next(place for place in seats if place["id"] == seat_id)["state"]


def test_confirmed_booking_cannot_be_deleted():
    client, _ = new_user()
    created = []
    try:
        session_id, seat = find_available_seat(client)
        r = client.post("/bookings", json={"session_id": session_id, "seat_ids": [seat["id"]]})
        assert r.status_code == 201, r.text
        booking = r.json()
        created.append(booking["id"])

        r = client.post(f"/bookings/{booking['id']}/confirm")
        assert r.status_code == 200, r.text

        r = client.delete(f"/bookings/{booking['id']}")

        assert r.status_code == 409, r.text
        error = r.json()["error"]
        assert error["code"] == "invalid_booking_status"
        assert error["trace_id"] == r.headers["X-Trace-Id"]
        my = client.get("/bookings").json()
        assert [b["status"] for b in my if b["id"] == booking["id"]] == ["CONFIRMED"]
        assert seat_state(client, session_id, seat["id"]) == "sold"
    finally:
        cancel_quietly(client, created)
