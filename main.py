import os
from dotenv import load_dotenv
from pydantic import BaseModel
import google.generativeai as genai
import ttkbootstrap as ttk
from ttkbootstrap.constants import *
from tkinter import scrolledtext, Frame
import tkinter as tk

# 🔹 Load Gemini API key
load_dotenv()
genai.configure(api_key=os.getenv("GEMINI_API_KEY"))

# 🔹 Pydantic User Model
class User(BaseModel):
    name: str
    member_id: str

# 🔹 Book Database
books = {
    "Guman Poetry": {"author": "Ali Khan", "available": True, "copies": 5},
    "Harry Potter": {"author": "J.K. Rowling", "available": True, "copies": 3},
    "The Alchemist": {"author": "Paulo Coelho", "available": True, "copies": 4},
    "Python Programming": {"author": "John Zelle", "available": True, "copies": 6},
    "To Kill a Mockingbird": {"author": "Harper Lee", "available": False, "copies": 0},
    "1984": {"author": "George Orwell", "available": True, "copies": 2},
    "The Great Gatsby": {"author": "F. Scott Fitzgerald", "available": False, "copies": 0},
    "Clean Code": {"author": "Robert C. Martin", "available": True, "copies": 5},
    "Rich Dad Poor Dad": {"author": "Robert Kiyosaki", "available": True, "copies": 3},
    "Web Development Basics": {"author": "Jane Doe", "available": True, "copies": 4}
}

# 🔹 SDK Decorators
def function_tool(func):
    return func

def input_guardrail(func):
    def wrapper(user_input, *args, **kwargs):
        if not any(word in user_input.lower() for word in ["book", "author", "available", "library", "timing", "hours", "borrow"]):
            return "❌ Sorry, I can only answer library-related questions."
        return func(user_input, *args, **kwargs)
    return wrapper

# 🔹 Function Tools
@function_tool
def search_book_tool(title: str):
    if title in books:
        return f"'{title}' exists in our library collection."
    return f"'{title}' not found in library."

@function_tool
def check_availability_tool(title: str, user: User):
    if not user.member_id.upper().startswith("M"):
        return "⚠️ Only registered members can check availability."
    book = books.get(title)
    if book:
        return f"{title} is {'Available ✅' if book['available'] else 'Not available ❌'}, Copies: {book['copies']}"
    return "Book not found"

@function_tool
def library_timings_tool():
    return "Library Timings: Mon-Fri: 9am - 6pm | Sat: 10am - 4pm | Sun: Closed"

# 🔹 Dynamic Instruction
def dynamic_instruction(user: User):
    return f"Hello {user.name}! Welcome to Fiza Library Assistant. Ask me about books, authors, availability, or timings."

# 🔹 RunContextWrapper
class RunContextWrapper:
    def __init__(self, user: User):
        self.user = user

# 🔹 Runner
class Runner:
    @staticmethod
    def run_sync(agent_func, user_input, context: RunContextWrapper):
        return agent_func(user_input, context.user)

# 🔹 Main Library Agent
@input_guardrail
def library_agent(user_input: str, user: User):
    lower_input = user_input.lower()
    
    # Check for library timings
    if "timing" in lower_input or "hours" in lower_input:
        return library_timings_tool()
    
    # Detect book title
    title_found = None
    for title in books.keys():
        if title.lower() in lower_input:
            title_found = title
            break
    
    if title_found:
        if any(word in lower_input for word in ["available", "borrow", "copies"]):
            return check_availability_tool(title_found, user)
        elif any(word in lower_input for word in ["author", "written"]):
            return f"The author of '{title_found}' is {books[title_found]['author']}."
        else:
            return search_book_tool(title_found)
    
    return "❌ Sorry, I couldn't understand your query. Ask about books, authors, or library timings."

# 🔹 Tkinter GUI
class LibraryApp:
    def __init__(self, root, user: User):
        self.root = root
        self.user = user
        self.root.title("Fiza Library Assistant")
        self.root.geometry("900x700")
        self.root.minsize(800, 600)

        style = ttk.Style("flatly")
        style.configure("Custom.TFrame", background="#f5f5f5")
        style.configure("Custom.TLabel", font=("Georgia", 12), background="#f5f5f5")
        style.configure("Chat.TLabel", font=("Georgia", 11), wraplength=400)
        style.configure("Sidebar.TButton", font=("Georgia", 10), padding=5)

        self.main_frame = Frame(self.root, bg="#e8f5e9")
        self.main_frame.pack(fill=tk.BOTH, expand=True)

        # Header
        header_frame = ttk.Frame(self.main_frame, style="Custom.TFrame")
        header_frame.pack(fill=tk.X, pady=10)
        ttk.Label(header_frame, text="Fiza Library Assistant", font=("Georgia", 24, "bold"), foreground="#2e7d32").pack()
        ttk.Label(header_frame, text=dynamic_instruction(self.user), font=("Georgia", 12, "italic"), foreground="#4caf50").pack()

        # Content frame
        content_frame = ttk.Frame(self.main_frame, style="Custom.TFrame")
        content_frame.pack(fill=tk.BOTH, expand=True, padx=10, pady=10)

        # Sidebar
        sidebar = ttk.Frame(content_frame, width=250, style="Custom.TFrame")
        sidebar.pack(side=tk.LEFT, fill=tk.Y, padx=(0, 10))
        ttk.Label(sidebar, text="Available Books", font=("Georgia", 14, "bold"), style="Custom.TLabel").pack(pady=10)
        for book in books.keys():
            btn = ttk.Button(sidebar, text=book, style="Sidebar.TButton", command=lambda b=book: self.input_field.insert(tk.END, b))
            btn.pack(fill=tk.X, padx=5, pady=2)

        # Chat area
        chat_frame = ttk.Frame(content_frame, style="Custom.TFrame")
        chat_frame.pack(side=tk.LEFT, fill=tk.BOTH, expand=True)

        self.chat_area = scrolledtext.ScrolledText(chat_frame, height=20, wrap=tk.WORD, font=("Georgia", 11),
                                                   bg="#ffffff", fg="#1a3c34", relief=tk.FLAT, padx=15, pady=15)
        self.chat_area.pack(fill=tk.BOTH, expand=True, padx=5, pady=5)
        self.chat_area.insert(tk.END, f"Welcome {self.user.name}! Ask about a book, author, availability, or library timings.\n")
        self.chat_area.config(state="disabled")

        # Input frame
        input_frame = ttk.Frame(self.main_frame, style="Custom.TFrame")
        input_frame.pack(fill=tk.X, padx=10, pady=10)

        self.input_field = ttk.Entry(input_frame, font=("Georgia", 11), style="Custom.TEntry")
        self.input_field.pack(side=tk.LEFT, fill=tk.X, expand=True, padx=(0, 5))
        self.input_field.bind("<Return>", self.handle_submit)

        send_button = ttk.Button(input_frame, text="Send", style="success.TButton", command=self.handle_submit)
        send_button.pack(side=tk.RIGHT)

        # Footer
        ttk.Label(self.main_frame, text="Type 'exit' to quit | Powered by Fiza Library Assistant", font=("Georgia", 10),
                  foreground="#666", style="Custom.TLabel").pack(pady=5)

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
        context = RunContextWrapper(self.user)
        response = Runner.run_sync(library_agent, user_input, context)
        self.display_message(f"Assistant: {response}", "bot")
        self.input_field.delete(0, tk.END)

    def display_message(self, message, msg_type):
        self.chat_area.config(state="normal")
        self.chat_area.insert(tk.END, f"{message}\n\n", msg_type)
        self.chat_area.see(tk.END)
        self.chat_area.config(state="disabled")

# 🔹 Main Program
def main():
    user = User(name="Fiza", member_id="M12345")
    root = ttk.Window(themename="flatly")
    app = LibraryApp(root, user)
    root.mainloop()

if __name__ == "__main__":
    main()
