from helpers import cancel_quietly, find_available_seat, new_user


def test_second_buyer_gets_conflict():
    first, _ = new_user()
    second, _ = new_user()
    created_first, created_second = [], []
    try:
        session_id, seat = find_available_seat(first)
        payload = {"session_id": session_id, "seat_ids": [seat["id"]]}

        # Перший покупець, бронювання місця
        r = first.post("/bookings", json=payload)
        assert r.status_code == 201, r.text
        created_first.append(r.json()["id"])

        # Другий покупець, бронювання того самого місця
        r = second.post("/bookings", json=payload)
        if r.status_code == 201:  # на зламаній системі бронь могла пройти, приберемо
            created_second.append(r.json()["id"])
        assert r.status_code == 409, r.text
        assert r.json()["error"]["code"] == "seat_already_held"
    finally:
        cancel_quietly(first, created_first)
        cancel_quietly(second, created_second)
