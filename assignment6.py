
#Library Management System


import sqlite3
from datetime import date, timedelta

class LibraryManagementSystem:
    """Library ka poora system - Books, Members aur Issue/Return sambhalta hai."""
    def __init__(self):
        self.conn = sqlite3.connect("library.db")
        self.cursor = self.conn.cursor()
        self.create_tables()

    def create_tables(self):
        # 3 Tables 
        self.cursor.execute("CREATE TABLE IF NOT EXISTS books (id INTEGER PRIMARY KEY AUTOINCREMENT, title TEXT, author TEXT, available INTEGER DEFAULT 1)")
        self.cursor.execute("CREATE TABLE IF NOT EXISTS members (id INTEGER PRIMARY KEY AUTOINCREMENT, name TEXT, phone TEXT)")
        self.cursor.execute("CREATE TABLE IF NOT EXISTS issued_books (id INTEGER PRIMARY KEY AUTOINCREMENT, book_id INTEGER, member_id INTEGER, issue_date TEXT, return_date TEXT)")
        self.conn.commit()

    def add_book(self):
        title = input("Enter Book Title: ")
        author = input("Enter Author: ")
        self.cursor.execute("INSERT INTO books (title, author, available) VALUES (?, ?, ?)", (title, author, 1))
        self.conn.commit()
        print("Book Added!")

    def search_book(self):
        keyword = input("Search Book: ")
        self.cursor.execute("SELECT * FROM books WHERE title LIKE ?", ('%' + keyword + '%',))
        for book in self.cursor.fetchall():
            print(book)

    def update_book(self):
        book_id = int(input("Enter Book ID: "))
        new_title = input("Enter New Title: ")
        self.cursor.execute("UPDATE books SET title = ? WHERE id = ?", (new_title, book_id))
        self.conn.commit()
        print("Book Updated!")

    def delete_book(self):
        book_id = int(input("Enter Book ID: "))
        self.cursor.execute("DELETE FROM books WHERE id = ?", (book_id,))
        self.conn.commit()
        print("Book Deleted!")

    def register_member(self):
        name = input("Enter Member Name: ")
        phone = input("Enter Phone: ")
        self.cursor.execute("INSERT INTO members (name, phone) VALUES (?, ?)", (name, phone))
        self.conn.commit()
        print("Member Registered!")

    def issue_book(self):
        book_id = int(input("Enter Book ID: "))
        member_id = int(input("Enter Member ID: "))
        self.cursor.execute("SELECT available FROM books WHERE id = ?", (book_id,))
        result = self.cursor.fetchone()
        if result is None or result[0] == 0:
            print("Ye kitab pehle se bahar hai, nahi de sakte!")
            return
        self.cursor.execute("INSERT INTO issued_books (book_id, member_id, issue_date, return_date) VALUES (?, ?, ?, ?)", (book_id, member_id, str(date.today()), None))
        self.cursor.execute("UPDATE books SET available = 0 WHERE id = ?", (book_id,))
        self.conn.commit()
        print("Book Issued!")

    def return_book(self):
        book_id = int(input("Enter Book ID: "))
        member_id = int(input("Enter Member ID: "))
        self.cursor.execute("SELECT issue_date FROM issued_books WHERE book_id = ? AND member_id = ? AND return_date IS NULL", (book_id, member_id))
        result = self.cursor.fetchone()
        if result is None:
            print("Ye kitab issue hi nahi hui!")
            return
        days = (date.today() - date.fromisoformat(result[0])).days
        fine = (days - 14) * 10 if days > 14 else 0
        print(f"Total din: {days}, Fine: Rs. {fine}")
        self.cursor.execute("UPDATE issued_books SET return_date = ? WHERE book_id = ? AND member_id = ? AND return_date IS NULL", (str(date.today()), book_id, member_id))
        self.cursor.execute("UPDATE books SET available = 1 WHERE id = ?", (book_id,))
        self.conn.commit()
        print("Book Returned!")

    def show_reports(self):
        print("--- Issued Books ---")
        self.cursor.execute("SELECT books.title, members.name FROM issued_books JOIN books ON issued_books.book_id = books.id JOIN members ON issued_books.member_id = members.id WHERE issued_books.return_date IS NULL")
        for row in self.cursor.fetchall(): print(row)
        print("--- Overdue Books (14 din se zyada) ---")
        limit_date = str(date.today() - timedelta(days=14))
        self.cursor.execute("SELECT books.title, members.name FROM issued_books JOIN books ON issued_books.book_id = books.id JOIN members ON issued_books.member_id = members.id WHERE issued_books.return_date IS NULL AND issue_date < ?", (limit_date,))
        for row in self.cursor.fetchall(): print(row)
        print("--- Most Popular Book ---")
        self.cursor.execute("SELECT books.title, COUNT(*) FROM issued_books JOIN books ON issued_books.book_id = books.id GROUP BY books.title ORDER BY COUNT(*) DESC LIMIT 1")
        print(self.cursor.fetchone())

system = LibraryManagementSystem()
while True:
    print("\n----- Library Management System-----")
    print("1. Add Book")
    print("2. Search Book")
    print("3. Update Book")
    print("4. Delete Book")
    print("5. Register Member")
    print("6. Issue Book")
    print("7. Return Book")
    print("8. Reports")
    print("9. Exit")

    choice = int(input("Enter choice: "))
    if choice == 1:
        system.add_book()
    elif choice == 2:
        system.search_book()
    elif choice == 3:
        system.update_book()
    elif choice == 4:
        system.delete_book()
    elif choice == 5:
        system.register_member()
    elif choice == 6:
        system.issue_book()
    elif choice == 7:
        system.return_book()
    elif choice == 8:
        system.show_reports()
    elif choice == 9:
        print("System Closed!");
        break
    else: print("Invalid choice!")