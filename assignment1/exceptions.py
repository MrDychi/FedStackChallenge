class LibraryError(Exception):
    """Base exception for library errors."""


class BookNotFoundError(LibraryError):
    """Raised when a book cannot be found."""


class MemberNotFoundError(LibraryError):
    """Raised when a member cannot be found."""


class CheckoutLimitError(LibraryError):
    """Raised when a member exceeds the checkout limit."""

class BookNotAvailableError(LibraryError):
    """Raised when a book is not available for checkout."""

class MaxFineError(LibraryError):
    """Raised when a member's fine exceeds the maximum allowed."""
