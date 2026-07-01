from __future__ import annotations

from datetime import date
from typing import Dict, List, Optional, Tuple

class Book:
    """
    Represents a book in the library.
    Attributes are immutable except for is_available, which can be changed when the book is checked out or returned.
    """

    def __init__(self, isbn: str, title: str, author: str):
        self._isbn = isbn
        self._title = title
        self._author = author
        self._is_available = True
    
    @property 
    def isbn(self) -> str:
        return self._isbn

    @isbn.setter
    def isbn(self, value: str) -> None:
        self._isbn = value

    @property
    def title(self) -> str:
        return self._title

    @title.setter
    def title(self, value: str) -> None:
        self._title = value

    @property
    def author(self) -> str:
        return self._author

    @author.setter
    def author(self, value: str) -> None:
        self._author = value

    @property
    def is_available(self) -> bool:
        return self._is_available

    @is_available.setter
    def is_available(self, value: bool) -> None:
        self._is_available = value

    def __repr__(self) -> str:
        return f"Book(isbn={self.isbn!r}, title={self.title!r}, author={self.author!r}, is_available={self.is_available})"

    def __str__(self) -> str:
        return f"Book: {self.title} | Author: {self.author} | ISBN: {self.isbn} | Available: {'Yes' if self.is_available else 'No'}"
        
class Member:
    """Represents a library member."""

    def __init__(self, member_id: str, name: str):
        self._member_id = member_id
        self._name = name
        self._fine_balance = 0.0

    @property
    def member_id(self) -> str:
        return self._member_id

    @property
    def name(self) -> str:
        return self._name

    @property
    def fine_balance(self) -> float:
        return self._fine_balance

    @fine_balance.setter
    def fine_balance(self, value: float) -> None:
        if value < 0:
            raise ValueError("Fine balance cannot be negative.")
        self._fine_balance = value

    def __repr__(self) -> str:
        return (
            f"Member(member_id={self._member_id!r}, name={self._name!r}, "
            f"fine_balance={self._fine_balance!r})"
        )

    def __str__(self) -> str:
        return f"Member: {self._name} | ID: {self._member_id} | Fine Balance: ${self._fine_balance:.2f}"