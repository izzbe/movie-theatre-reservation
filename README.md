# Movie Theatre Reservation System

A simple in-memory movie theatre reservation system in Python (stdlib only).

## Features
- Create movies with a title and duration
- Create screening rooms with a seating capacity
- Schedule screenings in a room at a start time (overlapping screenings in the same room are rejected; optional cleaning buffer)
- Retrieve scheduled screenings (filter by movie/room/time) and their available seats
- Reserve a seat for a screening (no double booking, seat range validated)
- Cancel a reservation

## Layout
```
theatre/
  models.py   # Movie, Room, Screening, Reservation dataclasses
  service.py  # TheatreService: all business logic, thread-safe via a lock
  errors.py   # NotFoundError, ValidationError, ConflictError
tests/        # unittest suite
main.py       # small demo
```

## Run
```bash
python main.py
python -m unittest -v
```

## Possible extensions
- REST API layer (FastAPI/Flask) on top of `TheatreService`
- Persistence (SQLite) with a unique constraint on (screening_id, seat_number)
- Seat holds with expiry, multi-seat bookings, row/column seat labels
