from __future__ import annotations

from datetime import date, timedelta

from .models import Book, Member
from .library import Library
from .exceptions import (
    BookNotFoundError,
    CheckoutLimitError,
    BookNotAvailableError,
    MemberNotFoundError,
    MaxFineError
)

def create_sample_library() -> Library:
    library = Library()
    library.add_book(Book(isbn="i1", title="The Martian", author="Alice Anderson"))
    library.add_book(Book(isbn="i2", title="The Road", author="Brian Brown"))
    library.add_book(Book(isbn="i3", title="Sapiens", author="Charlie Chan"))

    library.register_member(Member(member_id="m1", name="Devin Davis"))
    library.register_member(Member(member_id="m2", name="Evelyn Evans"))
    return library

def main():
    print("Welcome to the Library Management System!")

    print("Creating a new sample library...")
    library = Library()
    print(str(library) + "\n")

    print("Adding Books 1-6 on first day...")
    try:
        library.add_book(Book(isbn="1234567890", title="Test Book", author="Author A"))
        library.add_book(Book(isbn="0987654321", title="Another Test Book", author="Author B"))
        library.add_book(Book(isbn="1111111111", title="Yet Another Test Book", author="Author C"))
        library.add_book(Book(isbn="2222222222", title="One Last Test Book", author="Author D"))
        library.add_book(Book(isbn="3333333333", title="Okay Another Test Book", author="Author E"))
        library.add_book(Book(isbn="4444444444", title="Last Test Book", author="Author F"))
        print(str(library) + "\n")
    except Exception as e:
        raise Exception(f"Unexpected error raised. {e}")

    print("Registering Members 1-4 on the following consecutive days...")
    try:
        library.register_member(Member(member_id="12345", name="John Doe"))
        library._advance_time(1)
        library.register_member(Member(member_id="54321", name="Jane Doe"))
        library._advance_time(1)
        library.register_member(Member(member_id="98765", name="Bob Smith"))
        library._advance_time(1)
        library.register_member(Member(member_id="11111", name="Alice Johnson"))
        library._advance_time(1)
        print(str(library) + "\n")
    except: 
        raise Exception(f"Unexpected error raised. {e}")

    print("Checking out initial books for members on consecutive days...")
    try:
        library.checkout_book(member_id="54321", isbn="1234567890")
        library._advance_time(1)
        library.checkout_book(member_id="54321", isbn="0987654321")
        library._advance_time(1)
        library.checkout_book(member_id="54321", isbn="1111111111")
        library._advance_time(1)
        library.checkout_book(member_id="98765", isbn="2222222222")
        library._advance_time(1)
        print(str(library) + "\n")
        print(f"Available books: {[book.isbn for book in library.get_available_books()]}")
    except: 
        raise Exception(f"Unexpected error raised. {e}")

    print("Now let's try to check out a book for a member that isn't registered for the library.")
    print("    Trying to check out a book for a member with id: 99999 (not registered)...")
    try: 
        library.checkout_book(member_id="99999", isbn="1234567890")
        raise Exception("Expected success, raising error.")
    except MemberNotFoundError as e:
        print(f"        Failed to check out book. Member not found. This is expected.\n")

    print("Now let's try to check out a book that isn't in the library.")
    print("    Trying to check out a book with isbn: 0000000000 (not in library)...")
    try:
        library.checkout_book(member_id="12345", isbn="0000000000")
        raise Exception("Expected success, raising error.")
    except BookNotFoundError as e:
        print(f"        Failed to check out book. Book not found. This is expected.\n")

    print("Now let's try to check out a book that is already checked out by someone else.")
    print("    Member 98765 wants to check out book with ISBN 1234567890, but it's already checked out by member id 54321. Let's try anyway...")
    try:
        library.checkout_book(member_id="98765", isbn="1234567890")
    except BookNotAvailableError as e:
        print(f"        Failed to check out book. Book owned by someone elese. This is expected.\n")

    print("Now let's try to check out a book for a member that has already checked out 3 books.")
    print("    Member 54321 already has 3 checked out books. Let's trying to check out another book for them...")
    try:
        library.checkout_book(member_id="54321", isbn="3333333333")
        raise Exception("Expected success, raising error.")
    except CheckoutLimitError as e:
        print(f"        Failed to check out book. Checkout limit has been reached. This is expected.\n")

    print("Let's remind ourselves the state of the library.")
    print(str(library) + "\n")

    print("Let's give our members some time to read their books...\n")

    print(f"It's now been {12} days and member 54321s want to return their books.")
    library._advance_time(12)
    try:
        library.return_book(member_id="54321", isbn="1234567890")
        library.return_book(member_id="54321", isbn="0987654321")
        library.return_book(member_id="54321", isbn="1111111111")
        if library.members["54321"].fine_balance != 1.5: raise Exception("ERROR: incorrect fine balance for member 54321.")
        print(f"Member 54321 has successfully checked out all his books:\n{str(library)}")
        print(f"Member 54321 now has a total fine of $1.50 because they returned one book 1 day late, and the another book 2 days late.\n")
    except Exception as e:
        raise Exception(f"Unexpected error raised. {e}")

    print(f"Member 54321 has also brought a fourth book with isbn 1029384756, this does not belong to this library.")
    try:
        library.return_book(member_id="54321", isbn="1029384756")
        raise Exception("Unexpected success, raising error.")
    except BookNotFoundError as e:
        print("    Failed to return book. This book does not belong to the library. This is expected.\n")

    print(f"Member 54321 has also brought a book that member 98765 has checked out (isbn: 2222222222)")
    try:
        library.return_book(member_id="54321", isbn="2222222222")
        raise Exception("Unexpected success, raising error")
    except BookNotFoundError as e:
        print("    Failed to return book. Book isbn 2222222222 belongs to member 98765, not 54321. This is expected.\n")
    
    print(f"A mysterious person appears wanting to return a book with isbn 4444444444. This person claims to have a member id of 89898.")
    try: 
        library.return_book(member_id="89898", isbn="4444444444")
        raise Exception("Unexpected success, raising error.")
    except Exception as e:
        print("    Failed to return book. Member not registered at this library. This is expected.\n")

    print(f"Let's check the state of our library once more:\n{str(library)}\n")

    print(f"Now let's wait until member 98765 comes back to return their book...\n")

    print(f"It's been 22 days and member 98765 has finally come back to return their book.")
    library._advance_time(22)
    try:
        library.return_book(member_id="98765", isbn="2222222222")
        print("    Return was successful")
        fine = library.calculate_fine("98765")
        print(f"    Member 98765 now has a fine of: ${fine:.2f} due to the late return.\n")
        if fine != 10.5: raise Exception()
    except Exception as e:
        raise Exception(f"Unexpected success, raising error. {e}")

    print(f"Member 98765 now wants to checkout book with isbn 3333333333.")
    try:
        library.checkout_book(member_id="98765", isbn="3333333333")
        raise Exception("Unexpected success, raising error.")
    except MaxFineError as e:
        print("    Checkout failed due to her balance being over $10. This is expected. \n")

    print(f'Here is the state of our library now:\n{library}\n')

    print(f"The owner wants to add a book with isbn 1234567890 to the library.")
    try:
        library.add_book(Book(isbn="1234567890", title="Title", author="Author"))
        raise Exception("Unexpected success, raising error.")
    except ValueError as e:
        print("    Adding this book failed because it's already in the library collection. This is expected.\n")

    print(f"The owner wants to create a member account with member id 12345.")
    try:
        library.register_member(Member(member_id="12345", name="Owner"))
        raise Exception("Unexpected success, raising error.")
    except ValueError as e:
        print("    Adding this member with this id failed because another member already has this id. This is expected. \n")
    
    # THINGS TO SHOW:
    # x showcase add_book()
    #   x ValueError
    # x showcase register_member()
    #   x ValueError
    # x showcase checkout_book()
    #   x MemberNotFoundError
    #   x BookNotFoundError
    #   x BookNotAvailableError
    #   x CheckoutLimitError
    #   x MaxFineError
    # x showcase return_book()
    #   x MemberNotFoundError
    #   x BookNotFoundError
    #   x BookNotFoundError
    # x showcase calculate_fine()
    #   x MemberNotFoundError
    # x showcase get_available_books()
    return

if __name__ == "__main__":
    main()
