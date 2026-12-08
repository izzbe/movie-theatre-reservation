from __future__ import annotations

from dataclasses import dataclass, field
from datetime import datetime, timedelta


@dataclass(frozen=True)
class Movie:
    id: int
    title: str
    duration_minutes: int


@dataclass(frozen=True)
class Room:
    id: int
    name: str
    capacity: int  # seats are numbered 1..capacity


@dataclass(frozen=True)
class Reservation:
    id: int
    screening_id: int
    seat_number: int
    customer_name: str


@dataclass
class Screening:
    id: int
    movie: Movie
    room: Room
    start_time: datetime
    # seat_number -> Reservation
    reservations: dict[int, Reservation] = field(default_factory=dict)

    @property
    def end_time(self) -> datetime:
        return self.start_time + timedelta(minutes=self.movie.duration_minutes)

    def overlaps(self, start: datetime, end: datetime) -> bool:
        # Half-open intervals: a screening ending at 20:00 doesn't clash with one starting at 20:00.
        return self.start_time < end and start < self.end_time

    @property
    def available_seats(self) -> list[int]:
        return [s for s in range(1, self.room.capacity + 1) if s not in self.reservations]
