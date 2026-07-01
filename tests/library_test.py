from datetime import date
import pytest

from assignment1.models import Book, Member
from assignment1.library import Library
from assignment1.exceptions import (
    MemberNotFoundError,
    BookNotFoundError,
    BookNotAvailableError,
    CheckoutLimitError,
    MaxFineError
)

@pytest.fixture
def book1():
    return Book(isbn="1234567890", title="Test Book", author="Author A")

@pytest.fixture
def book2():
    return Book(isbn="0987654321", title="Another Test Book", author="Author B")

@pytest.fixture
def book3():
    return Book(isbn="1111111111", title="Yet Another Test Book", author="Author C")

@pytest.fixture
def book4():
    return Book(isbn="2222222222", title="One Last Test Book", author="Author D")

@pytest.fixture
def book5():
    return Book(isbn="3333333333", title="Okay Another Test Book", author="Author E")

@pytest.fixture
def book6():
    return Book(isbn="4444444444", title="Last Test Book", author="Author F")

@pytest.fixture
def member1():
    return Member(member_id="12345", name="John Doe")

@pytest.fixture
def member2():
    return Member(member_id="54321", name="Jane Doe")

@pytest.fixture
def member3():
    return Member(member_id="98765", name="Bob Smith")

@pytest.fixture
def member4():
    return Member(member_id="11111", name="Alice Johnson")

@pytest.fixture
def library():
    return Library()

@pytest.fixture
def populated_library(book1, book2, book3, book4, book5, member1, member2, member3):
    library = Library()
    library.add_book(book1)
    library.add_book(book2)
    library.add_book(book3)
    library.add_book(book4)
    library.add_book(book5)
    library.register_member(member1)
    library.register_member(member2)
    library.register_member(member3)
    # let member1 have outstanding fines
    member1.fine_balance = 10.1

    # let member2 have maxed out borrowed books
    library.member_checkouts[member2.member_id] = {
        book1.isbn: date.today(),
        book2.isbn: date.today(),
        book3.isbn: date.today()
    }
    library.books[book1.isbn].is_available = False
    library.books[book2.isbn].is_available = False
    library.books[book3.isbn].is_available = False
    library.member_history[member2.member_id] = [
        (library.current_date, "checkout", book1.isbn),
        (library.current_date, "checkout", book2.isbn),
        (library.current_date, "checkout", book3.isbn)
    ]

    # let member3 be able to borrow books
    member3.fine_balance = 9.5
    library.member_checkouts[member3.member_id] = {
        book4.isbn: date.today()
    }
    library.books[book4.isbn].is_available = False
    library.member_history[member3.member_id] = [
        (library.current_date, "checkout", book4.isbn)
    ]

    return library

@pytest.mark.parametrize(
    "library_fixture,book_fixture,expected", 
    [
        ("library", "book1", None), 
        ("library", "book2", None), 
        ("library", "book3", None), 
        ("library", "book4", None),
        ("library", "book5", None),
        ("populated_library", "book1", ValueError),
        ("populated_library", "book2", ValueError),
        ("populated_library", "book3", ValueError),
        ("populated_library", "book4", ValueError),
        ("populated_library", "book5", ValueError)
    ]
)
def test_add_book(request,library_fixture, book_fixture, expected) -> None:
    library = request.getfixturevalue(library_fixture)
    book = request.getfixturevalue(book_fixture)
    if expected:
        with pytest.raises(expected):
            library.add_book(book)
    else:
        library.add_book(book)
        assert library.books[book.isbn] == book
        assert book.is_available == True

@pytest.mark.parametrize(
    "library_fixture,member_fixture,expected",
    [
        ("library", "member1", None), 
        ("library", "member2", None), 
        ("library", "member3", None), 
        ("populated_library", "member1", ValueError),
        ("populated_library", "member2", ValueError),
        ("populated_library", "member3", ValueError)
    ]
)
def test_register_member(request, library_fixture, member_fixture, expected):
    library = request.getfixturevalue(library_fixture)
    member = request.getfixturevalue(member_fixture)
    if expected:
        with pytest.raises(expected):
            library.register_member(member)
    else:
        library.register_member(member)
        assert library.members[member.member_id] == member

@pytest.mark.parametrize(
    "library_fixture,member_fixture,book_fixture,expected",
    [
        ("populated_library", "member4", "book1", MemberNotFoundError),
        ("populated_library", "member3", "book6", BookNotFoundError),
        ("populated_library", "member3", "book2", BookNotAvailableError),
        ("populated_library", "member2", "book5", CheckoutLimitError),
        ("populated_library", "member1", "book5", MaxFineError), 
        ("populated_library", "member3", "book5", None)
    ]
)
def test_checkout_book(request, library_fixture, member_fixture, book_fixture, expected):
    library = request.getfixturevalue(library_fixture)
    member = request.getfixturevalue(member_fixture)
    book = request.getfixturevalue(book_fixture)
    if expected:
        with pytest.raises(expected):
            library.checkout_book(member.member_id, book.isbn)
    else:
        library.checkout_book(member.member_id, book.isbn)
        assert book.isbn in library.member_checkouts[member.member_id].keys()
        assert book.is_available == False
    pass

@pytest.mark.parametrize(
    "library_fixture,member_fixture,book_fixture,expected",
    [
        ("populated_library","member4", "book1", MemberNotFoundError),
        ("populated_library", "member1", "book6", BookNotFoundError), # Book not found
        ("populated_library", 'member2', "book4", BookNotFoundError), # Book not checked out by user
        ("populated_library", "member2", "book1", None),
        ("populated_library", "member2", "book2", None),
        ("populated_library", "member2", "book3", None),
        ("populated_library", "member3", "book4", None)
    ]
)
def test_return_book(request, library_fixture, member_fixture, book_fixture, expected):
    library = request.getfixturevalue(library_fixture)
    member = request.getfixturevalue(member_fixture)
    book = request.getfixturevalue(book_fixture)
    if expected:
        with pytest.raises(expected):
            library.return_book(member.member_id, book.isbn)
    else:
        library.return_book(member.member_id, book.isbn)
        assert book.isbn not in library.member_checkouts[member.member_id].keys()
        assert book.is_available == True
    pass

@pytest.mark.parametrize(
    "library_fixture,member_fixture,expected",
    [
        ("populated_library", "member1", 10.1),
        ("populated_library", "member2", 0.0),
        ("populated_library", "member3", 9.5),
        ("populated_library", "member4", MemberNotFoundError)
    ]
)
def test_calculate_fine(request, library_fixture, member_fixture, expected):
    library = request.getfixturevalue(library_fixture)
    member = request.getfixturevalue(member_fixture)
    if expected and isinstance(expected, type) and issubclass(expected, Exception):
        with pytest.raises(expected):
            library.calculate_fine(member.member_id)
    else:
        fine = library.calculate_fine(member.member_id)
        assert fine == expected

@pytest.mark.parametrize(
    "library_fixture,expected",
    [
        ("populated_library", 1),
        ("library", 0)
    ]
)
def test_get_available_books(request, library_fixture, expected):
    library = request.getfixturevalue(library_fixture)
    available_books = library.get_available_books()
    assert len(available_books) == expected
