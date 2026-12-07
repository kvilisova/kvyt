from helpers import cancel_quietly, find_available_seat, new_user

client, _ = new_user()
session_id, _ = find_available_seat(client)
seats = client.get(f"/sessions/{session_id}/seats").json()["seats"]

by_price = {}
for s in seats:
    if s["state"] == "available":
        by_price.setdefault(s["price_uah"], s)  # по одному місцю на кожну ціну

for price, seat in sorted(by_price.items()):
    r = client.post("/bookings", json={"session_id": session_id, "seat_ids": [seat["id"]]})
    b = r.json()
    print(f"ціна місця {price}: статус {r.status_code}, "
          f"items.price_uah {b['items'][0]['price_uah']}, total_uah {b['total_uah']}, "
          f"trace_id {r.headers['X-Trace-Id']}")
    cancel_quietly(client, [b["id"]])
