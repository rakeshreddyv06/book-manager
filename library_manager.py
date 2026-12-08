import json
import os

DATA_FILE = "library_data.json"


class BookNode:
    """Represents a single book node in the linked list."""
    def __init__(self, book_id: int, title: str, author: str,
                 is_issued: bool = False, issued_to: str = None):
        self.book_id = book_id
        self.title = title
        self.author = author
        self.is_issued = is_issued
        self.issued_to = issued_to
        self.next = None

    def to_dict(self) -> dict:
        """Converts node data into a dictionary for JSON serialization."""
        return {
            "book_id": self.book_id,
            "title": self.title,
            "author": self.author,
            "is_issued": self.is_issued,
            "issued_to": self.issued_to
        }


class LibraryLinkedList:
    """Manages books using a Singly Linked List with JSON file persistence."""
    def __init__(self, filename: str = DATA_FILE):
        self.head = None
        self.size = 0
        self.filename = filename
        self.load_from_file()

    def _find_by_id(self, book_id: int):
        """Internal helper to locate a BookNode by its unique ID."""
        current = self.head
        while current:
            if current.book_id == book_id:
                return current
            current = current.next
        return None

    def _append_node(self, new_node: BookNode) -> None:
        """Internal helper to append a BookNode to the tail of the linked list."""
        if self.head is None:
            self.head = new_node
        else:
            current = self.head
            while current.next:
                current = current.next
            current.next = new_node
        self.size += 1

    def save_to_file(self) -> None:
        """Traverses the linked list and saves all nodes to a JSON file."""
        records = []
        current = self.head
        while current:
            records.append(current.to_dict())
            current = current.next

        with open(self.filename, "w", encoding="utf-8") as file:
            json.dump(records, file, indent=4)

    def load_from_file(self) -> None:
        """Rebuilds the linked list from the JSON file on startup."""
        if not os.path.exists(self.filename):
            return

        try:
            with open(self.filename, "r", encoding="utf-8") as file:
                records = json.load(file)
                for item in records:
                    node = BookNode(
                        book_id=item["book_id"],
                        title=item["title"],
                        author=item["author"],
                        is_issued=item.get("is_issued", False),
                        issued_to=item.get("issued_to", None)
                    )
                    self._append_node(node)
        except (json.JSONDecodeError, KeyError):
            print("[Warning] Data file was corrupted. Starting with an empty library.")

    def add_book(self, book_id: int, title: str, author: str, silent: bool = False) -> None:
        """Adds a new book and auto-saves."""
        if self._find_by_id(book_id):
            if not silent:
                print(f"[Error] Book ID {book_id} already exists.")
            return

        new_node = BookNode(book_id, title.strip(), author.strip())
        self._append_node(new_node)
        self.save_to_file()

        if not silent:
            print(f"[Success] Added '{new_node.title}' (ID: {book_id}).")

    def issue_book(self, book_id: int, borrower: str) -> None:
        """Marks an available book as issued and auto-saves."""
        book = self._find_by_id(book_id)
        if not book:
            print(f"[Error] Book ID {book_id} not found.")
            return
        if book.is_issued:
            print(f"[Unavailable] '{book.title}' is already issued to {book.issued_to}.")
            return

        book.is_issued = True
        book.issued_to = borrower.strip()
        self.save_to_file()
        print(f"[Success] '{book.title}' issued to {book.issued_to}.")

    def return_book(self, book_id: int) -> None:
        """Marks an issued book as returned and auto-saves."""
        book = self._find_by_id(book_id)
        if not book:
            print(f"[Error] Book ID {book_id} not found.")
            return
        if not book.is_issued:
            print(f"[Info] '{book.title}' is already in the library.")
            return

        prev_borrower = book.issued_to
        book.is_issued = False
        book.issued_to = None
        self.save_to_file()
        print(f"[Success] '{book.title}' returned by {prev_borrower}.")

    def search_books(self, query: str) -> None:
        """Searches by exact Book ID or case-insensitive Title/Author."""
        query = query.strip().lower()
        current = self.head
        matches = 0

        print("\n--- Search Results ---")
        while current:
            id_match = str(current.book_id) == query
            text_match = query in current.title.lower() or query in current.author.lower()

            if id_match or text_match:
                status = f"Issued to {current.issued_to}" if current.is_issued else "Available"
                print(f"ID: {current.book_id} | Title: {current.title} | Author: {current.author} | Status: {status}")
                matches += 1
            current = current.next

        if matches == 0:
            print("No matching books found.")

    def delete_book(self, book_id: int) -> None:
        """Removes a book node from the linked list and auto-saves."""
        if self.head is None:
            print("[Error] Library is empty.")
            return

        # Case 1: Deleting the head node
        if self.head.book_id == book_id:
            if self.head.is_issued:
                print(f"[Blocked] Cannot delete '{self.head.title}' while issued to {self.head.issued_to}.")
                return
            removed_title = self.head.title
            self.head = self.head.next
            self.size -= 1
            self.save_to_file()
            print(f"[Success] Deleted '{removed_title}' (ID: {book_id}).")
            return

        # Case 2: Deleting a middle or tail node
        prev = self.head
        current = self.head.next
        while current:
            if current.book_id == book_id:
                if current.is_issued:
                    print(f"[Blocked] Cannot delete '{current.title}' while issued to {current.issued_to}.")
                    return
                prev.next = current.next
                self.size -= 1
                self.save_to_file()
                print(f"[Success] Deleted '{current.title}' (ID: {book_id}).")
                return
            prev = current
            current = current.next

        print(f"[Error] Book ID {book_id} not found.")

    def display_all(self) -> None:
        """Displays all books in a formatted table."""
        if self.head is None:
            print("\n[Info] No books in the library.")
            return

        print(f"\n{'ID':<8} {'Title':<28} {'Author':<22} {'Status'}")
        print("-" * 80)
        current = self.head
        while current:
            status = f"Issued ({current.issued_to})" if current.is_issued else "Available"
            print(f"{current.book_id:<8} {current.title:<28} {current.author:<22} {status}")
            current = current.next
        print("-" * 80)
        print(f"Total Books: {self.size}")


def get_valid_int(prompt: str) -> int:
    """Safely reads integer input without crashing."""
    while True:
        try:
            return int(input(prompt))
        except ValueError:
            print("[Invalid Input] Please enter a numeric value.")


def main():
    library = LibraryLinkedList()

    # Seed sample books only on the very first run (when no data file exists yet)
    if library.size == 0 and not os.path.exists(DATA_FILE):
        library.add_book(101, "Clean Code", "Robert C. Martin", silent=True)
        library.add_book(102, "Introduction to Algorithms", "Thomas H. Cormen", silent=True)
        library.add_book(103, "Design Patterns", "Erich Gamma", silent=True)

    while True:
        print("\n====== LIBRARY BOOK MANAGER ======")
        print("1. Add Book")
        print("2. Issue Book")
        print("3. Return Book")
        print("4. Search Book (ID / Title / Author)")
        print("5. Delete Book")
        print("6. Display All Books")
        print("7. Exit")

        choice = input("Select an option (1-7): ").strip()

        if choice == "1":
            book_id = get_valid_int("Enter Book ID: ")
            title = input("Enter Book Title: ")
            author = input("Enter Author Name: ")
            if title.strip() and author.strip():
                library.add_book(book_id, title, author)
            else:
                print("[Error] Title and Author cannot be empty.")

        elif choice == "2":
            book_id = get_valid_int("Enter Book ID to issue: ")
            borrower = input("Enter Borrower Name: ")
            if borrower.strip():
                library.issue_book(book_id, borrower)
            else:
                print("[Error] Borrower name cannot be empty.")

        elif choice == "3":
            book_id = get_valid_int("Enter Book ID to return: ")
            library.return_book(book_id)

        elif choice == "4":
            query = input("Enter Book ID, Title, or Author to search: ")
            library.search_books(query)

        elif choice == "5":
            book_id = get_valid_int("Enter Book ID to delete: ")
            library.delete_book(book_id)

        elif choice == "6":
            library.display_all()

        elif choice == "7":
            print("All changes are saved in library_data.json. Goodbye!")
            break

        else:
            print("[Invalid Choice] Please pick a number between 1 and 7.")

    input("\nPress Enter to return to the menu...")
    

if __name__ == "__main__":
    main()
