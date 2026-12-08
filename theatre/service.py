from __future__ import annotations

import itertools
import threading
from datetime import datetime, timedelta

from .errors import ConflictError, NotFoundError, ValidationError
from .models import Movie, Reservation, Room, Screening


class TheatreService:
    """In-memory movie theatre reservation system.

    All public methods are guarded by a single lock so concurrent callers
    can't double-book the same seat.
    """

    def __init__(self, cleaning_buffer_minutes: int = 0) -> None:
        self._movies: dict[int, Movie] = {}
        self._rooms: dict[int, Room] = {}
        self._screenings: dict[int, Screening] = {}
        self._reservations: dict[int, Reservation] = {}
        self._ids = itertools.count(1)
        self._lock = threading.RLock()
        self._buffer = timedelta(minutes=cleaning_buffer_minutes)

    # ---------------------------------------------------------------- movies
    def create_movie(self, title: str, duration_minutes: int) -> Movie:
        title = (title or "").strip()
        if not title:
            raise ValidationError("title must be non-empty")
        if not isinstance(duration_minutes, int) or duration_minutes <= 0:
            raise ValidationError("duration_minutes must be a positive integer")
        with self._lock:
            movie = Movie(next(self._ids), title, duration_minutes)
            self._movies[movie.id] = movie
            return movie

    def get_movie(self, movie_id: int) -> Movie:
        try:
            return self._movies[movie_id]
        except KeyError:
            raise NotFoundError(f"movie {movie_id} not found") from None

    # ----------------------------------------------------------------- rooms
    def create_room(self, name: str, capacity: int) -> Room:
        name = (name or "").strip()
        if not name:
            raise ValidationError("name must be non-empty")
        if not isinstance(capacity, int) or capacity <= 0:
            raise ValidationError("capacity must be a positive integer")
        with self._lock:
            room = Room(next(self._ids), name, capacity)
            self._rooms[room.id] = room
            return room

    def get_room(self, room_id: int) -> Room:
        try:
            return self._rooms[room_id]
        except KeyError:
            raise NotFoundError(f"room {room_id} not found") from None

    # ------------------------------------------------------------ screenings
    def schedule_screening(self, movie_id: int, room_id: int, start_time: datetime) -> Screening:
        with self._lock:
            movie = self.get_movie(movie_id)
            room = self.get_room(room_id)
            end_time = start_time + timedelta(minutes=movie.duration_minutes)
            for s in self._screenings.values():
                if s.room.id == room_id and s.overlaps(start_time - self._buffer, end_time + self._buffer):
                    raise ConflictError(
                        f"room {room.name!r} is busy {s.start_time:%H:%M}-{s.end_time:%H:%M} "
                        f"({s.movie.title})"
                    )
            screening = Screening(next(self._ids), movie, room, start_time)
            self._screenings[screening.id] = screening
            return screening

    def get_screening(self, screening_id: int) -> Screening:
        try:
            return self._screenings[screening_id]
        except KeyError:
            raise NotFoundError(f"screening {screening_id} not found") from None

    def list_screenings(
        self,
        *,
        movie_id: int | None = None,
        room_id: int | None = None,
        start: datetime | None = None,
        end: datetime | None = None,
    ) -> list[Screening]:
        """Screenings sorted by start time, optionally filtered."""
        with self._lock:
            result = [
                s
                for s in self._screenings.values()
                if (movie_id is None or s.movie.id == movie_id)
                and (room_id is None or s.room.id == room_id)
                and (start is None or s.start_time >= start)
                and (end is None or s.start_time < end)
            ]
        return sorted(result, key=lambda s: (s.start_time, s.room.id))

    def get_available_seats(self, screening_id: int) -> list[int]:
        with self._lock:
            return self.get_screening(screening_id).available_seats

    # ---------------------------------------------------------- reservations
    def reserve_seat(self, screening_id: int, seat_number: int, customer_name: str) -> Reservation:
        customer_name = (customer_name or "").strip()
        if not customer_name:
            raise ValidationError("customer_name must be non-empty")
        with self._lock:
            screening = self.get_screening(screening_id)
            if not isinstance(seat_number, int) or not 1 <= seat_number <= screening.room.capacity:
                raise ValidationError(f"seat must be between 1 and {screening.room.capacity}")
            if seat_number in screening.reservations:
                raise ConflictError(f"seat {seat_number} is already reserved")
            reservation = Reservation(next(self._ids), screening_id, seat_number, customer_name)
            screening.reservations[seat_number] = reservation
            self._reservations[reservation.id] = reservation
            return reservation

    def get_reservation(self, reservation_id: int) -> Reservation:
        try:
            return self._reservations[reservation_id]
        except KeyError:
            raise NotFoundError(f"reservation {reservation_id} not found") from None

    def cancel_reservation(self, reservation_id: int) -> Reservation:
        with self._lock:
            reservation = self.get_reservation(reservation_id)
            del self._reservations[reservation_id]
            del self._screenings[reservation.screening_id].reservations[reservation.seat_number]
            return reservation
