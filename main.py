"""Quick demo: python main.py"""
from datetime import datetime

from theatre import ConflictError, TheatreService

svc = TheatreService()
dune = svc.create_movie("Dune", 155)
up = svc.create_movie("Up", 96)
room = svc.create_room("Room A", 5)

s1 = svc.schedule_screening(dune.id, room.id, datetime(2026, 12, 8, 18, 0))
s2 = svc.schedule_screening(up.id, room.id, datetime(2026, 12, 8, 21, 0))

try:
    svc.schedule_screening(up.id, room.id, datetime(2026, 12, 8, 19, 0))
except ConflictError as e:
    print("Overlap rejected:", e)

r = svc.reserve_seat(s1.id, 3, "Alice")
try:
    svc.reserve_seat(s1.id, 3, "Bob")
except ConflictError as e:
    print("Double booking rejected:", e)

for s in svc.list_screenings():
    print(f"{s.start_time:%Y-%m-%d %H:%M}  {s.movie.title:<6} {s.room.name}  free seats: {s.available_seats}")

svc.cancel_reservation(r.id)
print("After cancel:", svc.get_available_seats(s1.id))
