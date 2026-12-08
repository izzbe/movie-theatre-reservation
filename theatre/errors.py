class TheatreError(Exception):
    """Base class for all reservation-system errors."""


class NotFoundError(TheatreError):
    """A referenced movie, room, screening or reservation does not exist."""


class ValidationError(TheatreError):
    """Input is malformed (bad duration, capacity, seat number, ...)."""


class ConflictError(TheatreError):
    """The request clashes with existing state (double booking, overlap, ...)."""
