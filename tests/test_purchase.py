
from helpers import cancel_quietly, find_available_seat, new_user


def test_purchase_one_seat():
    # 1. Новий користувач — замість логіну anna
    client, _ = new_user()
    created = []
    try:
        # 2. Подія → сеанс → вільне місце
        session_id, seat = find_available_seat(client)

        # 3. Бронь
        r = client.post("/bookings", json={"session_id": session_id, "seat_ids": [seat["id"]]})
        assert r.status_code == 201, r.text
        booking = r.json()
        created.append(booking["id"])
        assert booking["status"] == "HELD"
        assert booking["total_uah"] == seat["price_uah"], f"trace_id: {r.headers.get('X-Trace-Id')}"

        # 4. Підтвердження
        r = client.post(f"/bookings/{booking['id']}/confirm")
        assert r.status_code == 200, r.text
        assert r.json()["status"] == "CONFIRMED"

        # 5. Бронь у моєму списку, місце продане
        my_ids = [my_booking["id"] for my_booking in client.get("/bookings").json()]
        assert booking["id"] in my_ids
        seats = client.get(f"/sessions/{session_id}/seats").json()["seats"]
        assert next(place for place in seats if place["id"] == seat["id"])["state"] == "sold"

        # 6. Прибирання
        r = client.post(f"/bookings/{booking['id']}/cancel")
        assert r.status_code == 200, r.text
        created.clear()
    finally:
        # Якщо тест упав раніше за крок 6 — прибираємо тут
        cancel_quietly(client, created)

