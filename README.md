# Technical Assessment - Dylan Chan

## Setup Instructions
1. Ensure Python 3.11+ is installed.
2. Create and activate a virtual environment.
```
python3 -m venv .venv
source .venv/bin/activate
```
3. Install depencies: 
```
python3 -m pip install -r requirements.txt
```
4. Run Assignment 1 Demo
```
python3 -m assignment1.main
```
5. Run Assignment 2 Demo
```
python3 -m assignment2.main
```
6. Run Unit Tests
```
cd Interview
pytest tests/library_test.py
pytest tests/order_processor_test.py
```
7. Deactivate virtual environment
```
deactivate
```


## Dependencies
All dependencies are located in the requirements.txt file.  
Follow setup instructions to download them properly.

## Sample Input/Output
### Assignment 1
*Both main and pytest use the same test data:
- book1: Book(isbn="1234567890", title="Test Book", author="Author A")
- book2: Book(isbn="0987654321", title="Another Test Book", author="Author B")
- book3: Book(isbn="1111111111", title="Yet Another Test Book", author="Author C")
- book4: Book(isbn="2222222222", title="One Last Test Book", author="Author D")
- book5: Book(isbn="3333333333", title="Okay Another Test Book", author="Author E")
- book6: Book(isbn="4444444444", title="Last Test Book", author="Author F")
- member1: Member(member_id="12345", name="John Doe")
- member2: Member(member_id="54321", name="Jane Doe")
- member3: Member(member_id="98765", name="Bob Smith")
- member4: Member(member_id="11111", name="Alice Johnson")

### Assignment 2
*All test data used is located in tests/sample_data.txt*  
At the top of the file are correctly formatted data.  
At the bottom of the file are poorly formatted rows along with a comment explaining what is wrong

## Assumptions
### Assignment 1 - Library Book Checkout System
*Assumptions made regarding Assignment 1*
- There can only exist 1 book of a given ISBN at a time.
- Trying to add a book that shared an ISBN with an existing book will raise an error.
- Fines only accumulate once the user has returned the book.

### Assignment 2 - Order Data Processing and Invoices
*Assumptions made regarding Assignment 2*
- OrderID must be a string that starts with ORD followed by numbers
- CustomerName must be a string
- ProductName must be a string
- Quantity must be a positive integer
- UnitPrice must be a positive float
- UnitPrice with decimal places past 2 will automatically be rounded down to the nearest cent
- OrderDate must be a valid yyyy-mm-dd format after the year 1900
- Discounts are always rounded down to the nearest cent.