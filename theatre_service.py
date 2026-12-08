"""Movie theatre reservation system - starter code.

Time is represented as minutes since midnight (e.g. 18:30 -> 1110).
Seats in a room are numbered 1..capacity.
"""


class TheatreService:
    def __init__(self) -> None:
        pass

    def create_movie(self, title: str, duration_minutes: int) -> int:
        """Create a movie and return its id."""
        raise NotImplementedError

    def create_room(self, capacity: int) -> int:
        """Create a screening room with the given seating capacity and return its id."""
        raise NotImplementedError

    def schedule_screening(self, movie_id: int, room_id: int, start_time: int) -> int:
        """Schedule a movie in a room at start_time and return the screening id."""
        raise NotImplementedError

    def get_screenings(self) -> list[int]:
        """Return the ids of all scheduled screenings."""
        raise NotImplementedError

    def get_available_seats(self, screening_id: int) -> list[int]:
        """Return the seat numbers that are still free for a screening."""
        raise NotImplementedError

    def reserve_seat(self, screening_id: int, seat_number: int) -> int:
        """Reserve a seat for a screening and return the reservation id."""
        raise NotImplementedError

    def cancel_reservation(self, reservation_id: int) -> bool:
        """Cancel a reservation. Return True if it was cancelled, False otherwise."""
        raise NotImplementedError


if __name__ == "__main__":
    service = TheatreService()
    movie = service.create_movie("Dune", 155)
    room = service.create_room(50)
    screening = service.schedule_screening(movie, room, 18 * 60)
    print(service.get_screenings())
    print(service.get_available_seats(screening))
    reservation = service.reserve_seat(screening, 1)
    print(service.cancel_reservation(reservation))
