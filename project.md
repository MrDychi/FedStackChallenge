# Technical Assessment Repository

**Read Carefully Before You Begin!** You will be assessed on your ability to follow instructions and your engineering judgment.

---

## Coding Assessment: Real-World Engineering

Welcome! This environment is designed to mirror a modern development workflow. You have access to an AI Coding Assistant integrated into this IDE. We expect you to use it to accelerate your work, but remember **we are evaluating your engineering decisions**, not the AI’s.

### Technical Stack

**Languages:** Java or Python ONLY

**Assistant Usage:** Use the AI for boilerplate, refactoring, and debugging.

> **Note:** Please do not copy-paste this entire README file into the assistant.

### Guidelines for Success

Think of the AI as a very fast, slightly overconfident junior pair programmer. It is excellent at following directions but requires you to provide the architectural vision and the final `sanity check.`

### Ownership and Verification

You are responsible for every line of code submitted. If the AI suggests a bug or an insecure pattern and you commit it, it reflects on your assessment. Always read and understand AI-generated code before incorporating it; you may be asked to explain the logic behind specific blocks during a follow-up interview.

### Optimization

AI often provides the `most likely` solution, which may not be the most performant or secure. Ensure the final output meets the specific constraints of the problem.

### Evaluation Criteria

We are looking for how you think, rather than how fast you type:

- **Problem Decomposition**: How you break a complex task into modular, manageable parts.
- **Critical Thinking**: Your ability to spot and correct AI `hallucinations` or inefficient patterns.
- **Code Quality**: Proper naming, modularity, and robust handling of edge cases.

Good luck! We’re excited to see what you build. See below for additional instructions related to your specific assignment(s).

---

## General Instructions

Complete the coding challenge assignments using Java or Python in the Uptime Studio IDE provided to you. A GitHub repository has been provisioned for you - clone it, complete your assignments, and push your code. Each assignment tests specific programming competencies and should be implemented with best practices for your chosen language. Java solutions should demonstrate proper object-oriented principles with strong typing. Python solutions should leverage Python's dynamic features while maintaining clear structure and type hints where appropriate.

## Deliverables

- GitHub repository URL (provided to you) with your completed code committed and pushed
- Complete source code with proper project structure (Java: src/ directory with package structure; Python: modules with proper imports)
- Unit tests for all core methods (Java: JUnit 5; Python: pytest or unittest)
- README.md with setup instructions, dependencies (Java: Maven/Gradle dependencies if any; Python: requirements.txt if needed), sample input/output, and assumptions documented
- Java: Include pom.xml (Maven) or build.gradle (Gradle) if using build tools; Python: Include any configuration files (setup.py, pyproject.toml) if applicable

## Implementation Steps

1. Access your provisioned GitHub repository and clone it to your Uptime Studio IDE workspace
2. Set up project structure: Java - organize in src/ directory with appropriate package structure; Python - create module structure with proper __init__.py files
3. Implement required classes following language conventions: Java - proper encapsulation with getters/setters, interfaces where appropriate; Python - use @property decorators, dunder methods, and Pythonic idioms
4. Write comprehensive unit tests: Java - JUnit 5 with @Test annotations; Python - pytest or unittest with appropriate fixtures
5. Document code: Java - Javadoc comments for public APIs; Python - docstrings (Google or NumPy style) for all public functions and classes
6. Ensure code quality: Java - follow Oracle Java conventions; Python - follow PEP 8, consider using tools like pylint or black
7. Commit your changes frequently with meaningful commit messages
8. Push your completed code to the provisioned GitHub repository

***⚠️ This assessment contains 2 assignments. You must complete ALL of them. Each assignment will be evaluated separately.***

## Assignment 1: Build a library book checkout system with borrowing rules

Build a library book checkout system that manages books and member borrowing. The system must enforce these rules: (1) Members can borrow a maximum of 3 books at a time, (2) Books are due 14 days from checkout date, (3) Overdue books incur a fine of $0.50 per day, (4) Members with unpaid fines over $10 cannot borrow new books. Implement the following classes: Book (isbn, title, author, isAvailable), Member (memberId, name, borrowedBooks, fineBalance), and Library (books, members). The Library class must provide these methods: addBook(), registerMember(), checkoutBook(memberId, isbn), returnBook(memberId, isbn), calculateFine(memberId), getAvailableBooks(), and getMemberBorrowingHistory(memberId). Include proper exception handling for scenarios like book not found, member not found, and checkout rule violations. Write a main program that demonstrates all operations using sample data. Python implementations should follow PEP 8 style guidelines and use appropriate data structures (lists, dictionaries). Java implementations should follow standard naming conventions and use appropriate collection types (ArrayList, HashMap).

**Languages:** java, python

## Assignment 2: Process order data from a text file and generate invoice summaries

Create an order processing application that reads order data from a text file and generates invoice summaries. The input file contains pipe-delimited records in this format: OrderID|CustomerName|ProductName|Quantity|UnitPrice|OrderDate (e.g., 'ORD001|John Smith|Laptop|2|999.99|2024-03-15'). The application must: (1) Parse the input file and handle malformed records by logging them to an error file, (2) Calculate line totals (quantity × unit price), (3) Apply a 10% discount for orders with line totals over $500, (4) Generate a summary report grouped by customer showing: customer name, number of orders, total items purchased, gross total, discount amount, and net total, (5) Write the summary report to an output file with properly formatted columns and a grand total row at the bottom. Include a sample input file with at least 15 orders across 5 different customers. Handle edge cases such as empty files, negative quantities, and invalid date formats. Python implementations should use appropriate file handling (with context managers) and string formatting methods. Java implementations should use try-with-resources for file operations and appropriate formatting utilities (String.format or DecimalFormat).

**Languages:** java, python
