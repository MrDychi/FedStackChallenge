from __future__ import annotations

import re
import json

from datetime import datetime, date, timedelta
from typing import Dict, List, Optional

from .models import Book, Member
from .exceptions import (
    BookNotFoundError,
    CheckoutLimitError,
    BookNotAvailableError,
    MemberNotFoundError,
    MaxFineError
)

class Library:
    """Encapsulates library operations and borrowing rules."""
    BORROW_LIMIT = 3 # number of books a member can borrow at a time
    CHECKOUT_PERIOD = 14 # number of days a book can be borrowed
    OVERDUE_FINE_PER_DAY = 0.50 # fine per day for overdue books
    MAX_FINE = 10.00 # maximum fine a member can accrue before being ineligible to borrow
    INDENT = 4

    def __init__(self, books: List[Book] = None, members: List[Member] = None) -> None:
        self.books: Dict[str, Book] = {} # maps ISBN to Book
        self.members: Dict[str, Member] = {} # maps member ID to Member
        self.current_date: date = date.today() # current date for calculating due dates and fines
        self.member_checkouts: Dict[str, Dict[str, date]] = {} # maps member ID to a dictionary of ISBN to due date
        self.member_history: Dict[str, List[Tuple[str, str, str]]] = {} # maps member ID to a list of actions (date, action, ISBN)
        
        if books:
            for book in books:
                self.add_book(book)
        if members:
            for member in members:
                self.register_member(member)


    def add_book(self, book: Book) -> None:
        """
        Adds a book to the library.
        Arguments: 
            book (Book): The book to add to the library.
        Retturns:
            None
        Raises:
            ValueError: If the book is already in the library.
        """
        if book.isbn in self.books:
            raise ValueError("Book already exists in the library")
        self.books[book.isbn] = book


    def register_member(self, member: Member) -> None:
        """
        Registers a new member in the library.
        Arguments:
            member (Member): The member to register.
        Returns:
            None
        Raises:
            ValueError: If the member is already registered in the library.
        """
        if member.member_id in self.members:
            raise ValueError("Member already registered in the library")
        self.members[member.member_id] = member
        self.member_history[member.member_id] = [(self.current_date, "registered", member.member_id)]


    def checkout_book(self, member_id: str, isbn: str) -> None:
        """
        Attempt to checkout a book for a member, enforcing borrowing rules.
        Arguments:
            member_id (str): The ID of the member checking out the book.
            isbn (str): The ISBN of the book to checkout.
        Returns:
            None
        Raises:
            MemberNotFoundError: If the member is not found.
            BookNotFoundError: If the book is not found.
            BookNotAvailableError: If the book is not available for checkout.
            CheckoutLimitError: If the member has reached the borrowing limit.
            MaxFineError: If the member has exceeded the maximum allowed fine.
        """
        # first check if member and book exist
        if member_id not in self.members:
            raise MemberNotFoundError(f"Member not found (id: {member_id})")
        if isbn not in self.books:
            raise BookNotFoundError(f"Book not found (isbn: {isbn})")

        # check if the book is available
        if not self.books.get(isbn).is_available:
            raise BookNotAvailableError(f"Book not available (isbn: {isbn})")

        # check if the member is eligible to borrow (2 rules)
        # Rule 1: Check if the member has reached the borrowing limit
        if len(self.member_checkouts.get(member_id, {})) >= self.BORROW_LIMIT:
            raise CheckoutLimitError("Member has reached the borrowing limit")

        # Rule 2: Check if the member has any outstanding fines
        fine = self.members.get(member_id).fine_balance
        if fine > self.MAX_FINE:
            raise MaxFineError(f"Member {member_id} has exceeded the maximum allowed ${self.MAX_FINE}: current fine is ${fine}")

        # If all checks pass, proceed with the checkout - add to the member's checkouts/history and set the book as unavailable
        # set book availability
        self.books[isbn].is_available = False
        # set member's checkouts
        if member_id not in self.member_checkouts:
            self.member_checkouts[member_id] = {}
        self.member_checkouts[member_id][isbn] = self.current_date
        # add to member's history
        self.member_history[member_id].append((self.current_date, "checkout", isbn))
        return


    def return_book(self, member_id: str, isbn: str) -> None:
        """
        Returns a book to the library.
        Arguments:
            member_id (str): The ID of the member returning the book.
            isbn (str): The ISBN of the book to return.
        Returns:
            None
        Raises:
            MemberNotFoundError: If the member is not found.
            BookNotFoundError: If the book is not found.
            BookNotFoundError: If the book is not checked out by the member.
        """
        # first check if member and book exist
        if member_id not in self.members:
            raise MemberNotFoundError(f"Member not found (id: {member_id})")
        if isbn not in self.books:
            raise BookNotFoundError(f"Book not found (isbn: {isbn})")

        # check if the book is checked out by the member
        if isbn not in self.member_checkouts.get(member_id, {}):
            raise BookNotFoundError(f"Member {member_id} has not checked out book (isbn: {isbn})")

        # If the book is checked out by the member, return it - set the book as available, check for fees, and update the member's checkout list/history
        # set availability
        self.books[isbn].is_available = True
        # calculate fees
        borrow_time = (self.current_date - self.member_checkouts[member_id][isbn]).days
        if borrow_time > self.CHECKOUT_PERIOD:
            current_fine = (borrow_time - self.CHECKOUT_PERIOD) * self.OVERDUE_FINE_PER_DAY
            self.members[member_id].fine_balance += current_fine
        # update member's checkout list
        del self.member_checkouts[member_id][isbn]
        # update member's history
        self.member_history[member_id].append((self.current_date, "return", isbn))
        return


    def calculate_fine(self, member_id: str) -> float:
        """
        Calculate the total fine for a member based on their borrowing history.
        Arguments:
            member_id (str): The ID of the member.
        Returns:
            float: The total fine for the member.
        Raises:
            MemberNotFoundError: If the member is not found.
        """
        if member_id not in self.members:
            raise MemberNotFoundError(f"Member not found (id: {member_id})")
        return self.members[member_id].fine_balance


    def get_available_books(self) -> List[Book]:
        """
        Returns a list of all available books in the library.
        Arguments:
            None
        Returns:
            List[Book]: A list of all available books in the library.
        """
        return [book for book in self.books.values() if book.is_available]


    def get_member_borrowing_history(self, member_id: str) -> List[Tuple[datetime, str, str]]:
        """
        Returns a list of all books borrowed/returned by a member with corresponding dates.
        Arguments:
            member_id (str): The ID of the member.
        Returns:
            List[Tuple[datetime, str, str]]: A list of all books borrowed/returned by the member with corresponding dates.
        Raises:
            MemberNotFoundError: If the member is not found.
        """
        if member_id not in self.members:
            raise MemberNotFoundError(f"Member not found (id: {member_id})")
        return self.member_history.get(member_id, [])

    
    def _advance_time(self, days: int) -> None:
        """
        Advances the current date by a specified number of days.
        Arguments:
            days (int): The number of days to advance.
        Returns:
            None
        """
        self.current_date += timedelta(days=days)

    def _members_to_string(self) -> str:
        """
        Returns a string representation of the members in the library.
        Arguments:
            None
        Returns:
            str: A string representation of the members in the library.
        """
        final_string = ""
        for member_id, member in self.members.items():
            final_string += f"{' '*self.INDENT*2}{member}\n"


        if final_string.endswith("\n"):
            final_string = final_string[:-1] # remove the last newline
        return final_string
    
    def _member_history_to_string(self) -> str:
        """
        Returns a string representation of the member history.
        (I don't like how the .json package does it)
        Arguments:
            None
        Returns:
            str: A string representation of the member history.
        """
        final_string = ""
        for member_id, actions in self.member_history.items():
            final_string += f"{' '*self.INDENT*2}{member_id}:\n"
            for action in actions:
                action_str = f"{action[0].strftime('%Y-%m-%d')} - {action[1]} - {action[2]}"
                final_string += f"{' '*self.INDENT*3}{action_str}\n"
        if final_string.endswith("\n"):
            final_string = final_string[:-1] # remove the last newline
        return final_string

    def __str__(self) -> str:
        return (
            f" ~~~LIBRARY~~~\n"
            # date
            f"{' '*self.INDENT*1}Current Date: {self.current_date}\n"
            # books
            f"{' '*self.INDENT*1}Books: {len(self.books)}\n"
            f"{"\n".join([' '*self.INDENT*2+str(book) for book in self.books.values()])}{'\n' if self.books else ''}"
            # members
            f"{' '*self.INDENT*1}Members: {len(self.members)}\n"
            f"{self._members_to_string()}{'\n' if self.members else ''}"
            # member action history
            f"{' '*self.INDENT*1}Member History: {'\n' if self.member_history else 'Nothing yet'}"
            f"{self._member_history_to_string()}"
        )
