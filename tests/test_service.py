import unittest
from datetime import datetime

from theatre import ConflictError, NotFoundError, TheatreService, ValidationError

T = datetime(2026, 12, 8, 18, 0)


class TheatreServiceTest(unittest.TestCase):
    def setUp(self):
        self.svc = TheatreService()
        self.movie = self.svc.create_movie("Dune", 120)
        self.room = self.svc.create_room("Room A", 3)
        self.screening = self.svc.schedule_screening(self.movie.id, self.room.id, T)

    # movies / rooms
    def test_create_movie_validates(self):
        with self.assertRaises(ValidationError):
            self.svc.create_movie("", 100)
        with self.assertRaises(ValidationError):
            self.svc.create_movie("X", 0)

    def test_create_room_validates(self):
        with self.assertRaises(ValidationError):
            self.svc.create_room("B", 0)

    # scheduling
    def test_overlapping_screening_in_same_room_rejected(self):
        with self.assertRaises(ConflictError):
            self.svc.schedule_screening(self.movie.id, self.room.id, T.replace(hour=19))

    def test_back_to_back_screening_allowed(self):
        s = self.svc.schedule_screening(self.movie.id, self.room.id, T.replace(hour=20))
        self.assertEqual(s.start_time, T.replace(hour=20))

    def test_same_time_different_room_allowed(self):
        other = self.svc.create_room("Room B", 10)
        self.svc.schedule_screening(self.movie.id, other.id, T)

    def test_cleaning_buffer(self):
        svc = TheatreService(cleaning_buffer_minutes=15)
        m = svc.create_movie("M", 60)
        r = svc.create_room("R", 1)
        svc.schedule_screening(m.id, r.id, T)
        with self.assertRaises(ConflictError):
            svc.schedule_screening(m.id, r.id, T.replace(hour=19, minute=10))
        svc.schedule_screening(m.id, r.id, T.replace(hour=19, minute=15))

    def test_schedule_unknown_movie_or_room(self):
        with self.assertRaises(NotFoundError):
            self.svc.schedule_screening(999, self.room.id, T)
        with self.assertRaises(NotFoundError):
            self.svc.schedule_screening(self.movie.id, 999, T)

    def test_list_screenings_sorted_and_filtered(self):
        other = self.svc.create_room("Room B", 10)
        early = self.svc.schedule_screening(self.movie.id, other.id, T.replace(hour=10))
        self.assertEqual([s.id for s in self.svc.list_screenings()], [early.id, self.screening.id])
        self.assertEqual([s.id for s in self.svc.list_screenings(room_id=other.id)], [early.id])

    # reservations
    def test_reserve_and_available_seats(self):
        self.assertEqual(self.svc.get_available_seats(self.screening.id), [1, 2, 3])
        self.svc.reserve_seat(self.screening.id, 2, "Alice")
        self.assertEqual(self.svc.get_available_seats(self.screening.id), [1, 3])

    def test_double_booking_rejected(self):
        self.svc.reserve_seat(self.screening.id, 1, "Alice")
        with self.assertRaises(ConflictError):
            self.svc.reserve_seat(self.screening.id, 1, "Bob")

    def test_invalid_seat_rejected(self):
        for seat in (0, 4, -1):
            with self.assertRaises(ValidationError):
                self.svc.reserve_seat(self.screening.id, seat, "Alice")

    def test_cancel_frees_seat(self):
        r = self.svc.reserve_seat(self.screening.id, 1, "Alice")
        self.svc.cancel_reservation(r.id)
        self.assertEqual(self.svc.get_available_seats(self.screening.id), [1, 2, 3])
        self.svc.reserve_seat(self.screening.id, 1, "Bob")

    def test_cancel_twice_raises(self):
        r = self.svc.reserve_seat(self.screening.id, 1, "Alice")
        self.svc.cancel_reservation(r.id)
        with self.assertRaises(NotFoundError):
            self.svc.cancel_reservation(r.id)


if __name__ == "__main__":
    unittest.main()
