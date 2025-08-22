import os
from dotenv import load_dotenv
import google.generativeai as genai
import ttkbootstrap as ttk
from ttkbootstrap.constants import *
from tkinter import scrolledtext, Canvas, Frame
import tkinter as tk

# 🔹 Load Gemini API key
load_dotenv()
genai.configure(api_key=os.getenv("GEMINI_API_KEY"))

# 🔹 Custom library data
books = {
    "Guman Poetry": {"author": "Ali Khan", "available": True},
    "Harry Potter": {"author": "J.K. Rowling", "available": True},
    "The Alchemist": {"author": "Paulo Coelho", "available": True},
    "Python Programming": {"author": "John Zelle", "available": True},
    "To Kill a Mockingbird": {"author": "Harper Lee", "available": False},
    "1984": {"author": "George Orwell", "available": True},
    "The Great Gatsby": {"author": "F. Scott Fitzgerald", "available": False},
    "Clean Code": {"author": "Robert C. Martin", "available": True},
    "Rich Dad Poor Dad": {"author": "Robert Kiyosaki", "available": True},
    "Web Development Basics": {"author": "Jane Doe", "available": True}
}

# 🔹 Handoff Agents
def handoff_agent_1(user_input):
    return f"[Handoff Agent 1] Sorry, I couldn't understand '{user_input}'. Please contact library staff."

def handoff_agent_2(user_input):
    return f"[Handoff Agent 2] Forwarding your query '{user_input}' to library support team."

# 🔹 Python functions
def check_book_availability(title):
    book = books.get(title)
    if book:
        return "Available " if book["available"] else "Not available ❌"
    return "Book not found"

def get_author(title):
    book = books.get(title)
    if book:
        return book["author"]
    return "Book not found"

# 🔹 Main Library Agent
def library_agent(user_input):
    user_input_lower = user_input.lower()

    # Detect book title from user input
    title_found = None
    for title in books.keys():
        if title.lower() in user_input_lower:
            title_found = title
            break

    if not title_found:
        return handoff_agent_1(user_input) + "\n" + handoff_agent_2(user_input)

    # Keywords for detection
    availability_keywords = ["available", "do you have", "can i borrow", "is it available", "borrow"]
    author_keywords = ["author", "who wrote", "who is the author", "written by"]

    if any(k in user_input_lower for k in availability_keywords):
        return check_book_availability(title_found)
    elif any(k in user_input_lower for k in author_keywords):
        return get_author(title_found)
    else:
        return handoff_agent_1(user_input) + "\n" + handoff_agent_2(user_input)

# 🔹 Enhanced Tkinter GUI
class LibraryApp:
    def __init__(self, root):
        self.root = root
        self.root.title("Fiza Library Assistant")
        self.root.geometry("900x700")
        self.root.minsize(800, 600)

        # Apply ttkbootstrap theme
        style = ttk.Style("flatly")
        style.configure("Custom.TFrame", background="#f5f5f5")
        style.configure("Custom.TLabel", font=("Georgia", 12), background="#f5f5f5")
        style.configure("Chat.TLabel", font=("Georgia", 11), wraplength=400)
        style.configure("Sidebar.TButton", font=("Georgia", 10), padding=5)

        # Main frame
        self.main_frame = Frame(self.root, bg="#e8f5e9")
        self.main_frame.pack(fill=tk.BOTH, expand=True)

        # Header
        header_frame = ttk.Frame(self.main_frame, style="Custom.TFrame")
        header_frame.pack(fill=tk.X, pady=10)
        ttk.Label(header_frame, text="Fiza Library Assistant", font=("Georgia", 24, "bold"), foreground="#2e7d32").pack()
        ttk.Label(header_frame, text="Discover knowledge, explore worlds, and ignite your curiosity", font=("Georgia", 12, "italic"), foreground="#4caf50").pack()

        # Content frame (sidebar + chat)
        content_frame = ttk.Frame(self.main_frame, style="Custom.TFrame")
        content_frame.pack(fill=tk.BOTH, expand=True, padx=10, pady=10)

        # Sidebar
        sidebar = ttk.Frame(content_frame, width=250, style="Custom.TFrame")
        sidebar.pack(side=tk.LEFT, fill=tk.Y, padx=(0, 10))
        ttk.Label(sidebar, text=" Available Books", font=("Georgia", 14, "bold"), style="Custom.TLabel").pack(pady=10)
        for book in books.keys():
            btn = ttk.Button(sidebar, text=book, style="Sidebar.TButton", command=lambda b=book: self.input_field.insert(tk.END, b))
            btn.pack(fill=tk.X, padx=5, pady=2)

        # Chat area
        chat_frame = ttk.Frame(content_frame, style="Custom.TFrame")
        chat_frame.pack(side=tk.LEFT, fill=tk.BOTH, expand=True)

        self.chat_area = scrolledtext.ScrolledText(chat_frame, height=20, wrap=tk.WORD, font=("Georgia", 11), bg="#ffffff", fg="#1a3c34", relief=tk.FLAT, padx=15, pady=15)
        self.chat_area.pack(fill=tk.BOTH, expand=True, padx=5, pady=5)
        self.chat_area.insert(tk.END, "Welcome to the Fiza Library Assistant! Ask about a book or click one from the sidebar.\n")
        self.chat_area.config(state="disabled")

        # Input frame
        input_frame = ttk.Frame(self.main_frame, style="Custom.TFrame")
        input_frame.pack(fill=tk.X, padx=10, pady=10)

        self.input_field = ttk.Entry(input_frame, font=("Georgia", 11), style="Custom.TEntry")
        self.input_field.pack(side=tk.LEFT, fill=tk.X, expand=True, padx=(0, 5))
        self.input_field.bind("<Return>", self.handle_submit)

        send_button = ttk.Button(input_frame, text="Send ", style="success.TButton", command=self.handle_submit)
        send_button.pack(side=tk.RIGHT)

        # Footer
        ttk.Label(self.main_frame, text="Type 'exit' to quit | Powered by Nature Library", font=("Georgia", 10), foreground="#666", style="Custom.TLabel").pack(pady=5)

        # Configure chat tags
        self.chat_area.tag_configure("user", foreground="#2e7d32", font=("Georgia", 11, "bold"), justify="right")
        self.chat_area.tag_configure("bot", foreground="#1a3c34", background="#e8f5e9", lmargin1=10, lmargin2=10)
        self.chat_area.tag_configure("error", foreground="#d32f2f", background="#ffebee")
        self.chat_area.tag_configure("system", foreground="#0288d1", background="#e3f2fd")

    def handle_submit(self, event=None):
        user_input = self.input_field.get().strip()
        if not user_input:
            self.display_message("⚠️ Input cannot be empty.", "error")
            return
        if user_input.lower() == "exit":
            self.display_message("Goodbye! The library is always here for you.", "system")
            self.root.after(1000, self.root.quit)
            return
        self.display_message(f"You: {user_input}", "user")
        response = library_agent(user_input)
        self.display_message(f" Assistant: {response}", "bot")
        self.input_field.delete(0, tk.END)

    def display_message(self, message, msg_type):
        self.chat_area.config(state="normal")
        self.chat_area.insert(tk.END, f"{message}\n\n", msg_type)
        self.chat_area.see(tk.END)
        self.chat_area.config(state="disabled")

# 🔹 Main Program
def main():
    root = ttk.Window(themename="flatly")
    app = LibraryApp(root)
    root.mainloop()

if __name__ == "__main__":
    main()
