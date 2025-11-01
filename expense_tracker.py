import tkinter as tk
from tkinter import messagebox, ttk
import sqlite3
import matplotlib.pyplot as plt
import numpy as np
from datetime import datetime

# -------------------- DATABASE SETUP --------------------
def init_db():
    conn = sqlite3.connect('expenses.db')
    cursor = conn.cursor()
    cursor.execute('''
        CREATE TABLE IF NOT EXISTS expenses(
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            category TEXT,
            amount REAL,
            date TEXT
        )
    ''')
    conn.commit()
    conn.close()

# -------------------- ADD EXPENSE --------------------
def add_expense():
    category = category_var.get()
    amount = amount_var.get()
    date = date_var.get()

    if category == "" or amount == "" or date == "":
        messagebox.showwarning("Input Error", "All fields are required!")
        return

    try:
        amount = float(amount)
    except ValueError:
        messagebox.showerror("Invalid Input", "Amount must be a number!")
        return

    conn = sqlite3.connect('expenses.db')
    cursor = conn.cursor()
    cursor.execute("INSERT INTO expenses (category, amount, date) VALUES (?, ?, ?)",
                   (category, amount, date))
    conn.commit()
    conn.close()

    messagebox.showinfo("Success", "Expense added successfully!")
    amount_var.set("")
    date_var.set("")
    load_expenses()

# -------------------- LOAD EXPENSES --------------------
def load_expenses():
    for row in tree.get_children():
        tree.delete(row)

    conn = sqlite3.connect('expenses.db')
    cursor = conn.cursor()
    cursor.execute("SELECT * FROM expenses")
    rows = cursor.fetchall()
    conn.close()

    for row in rows:
        tree.insert("", tk.END, values=row)

# -------------------- SHOW STATS --------------------
def show_statistics():
    conn = sqlite3.connect('expenses.db')
    cursor = conn.cursor()
    cursor.execute("SELECT category, SUM(amount) FROM expenses GROUP BY category")
    data = cursor.fetchall()
    conn.close()

    if not data:
        messagebox.showinfo("No Data", "No expenses to analyze yet!")
        return

    categories = [row[0] for row in data]
    amounts = [row[1] for row in data]

    total = np.sum(amounts)
    avg = np.mean(amounts)
    max_spent = np.max(amounts)

    stats_msg = f"Total Spent: ₹{total:.2f}\nAverage per Category: ₹{avg:.2f}\nHighest Category: ₹{max_spent:.2f}"
    messagebox.showinfo("Expense Stats", stats_msg)

    # Pie Chart
    plt.figure(figsize=(6, 6))
    plt.pie(amounts, labels=categories, autopct='%1.1f%%', startangle=90)
    plt.title("Category-wise Expense Distribution")
    plt.show()

# -------------------- MAIN WINDOW --------------------
root = tk.Tk()
root.title("💸 Monthly Expense Tracker")
root.geometry("700x600")
root.configure(bg="#f0f5f9")

# -------------------- VARIABLES --------------------
category_var = tk.StringVar()
amount_var = tk.StringVar()
date_var = tk.StringVar(value=datetime.now().strftime("%Y-%m-%d"))

# -------------------- GUI LAYOUT --------------------
title_label = tk.Label(root, text="Monthly Expense Tracker", font=("Arial", 20, "bold"), bg="#f0f5f9", fg="#333")
title_label.pack(pady=10)

form_frame = tk.Frame(root, bg="#f0f5f9")
form_frame.pack(pady=10)

tk.Label(form_frame, text="Category:", font=("Arial", 12), bg="#f0f5f9").grid(row=0, column=0, padx=10, pady=5)
tk.Entry(form_frame, textvariable=category_var, width=25).grid(row=0, column=1, pady=5)

tk.Label(form_frame, text="Amount (₹):", font=("Arial", 12), bg="#f0f5f9").grid(row=1, column=0, padx=10, pady=5)
tk.Entry(form_frame, textvariable=amount_var, width=25).grid(row=1, column=1, pady=5)

tk.Label(form_frame, text="Date (YYYY-MM-DD):", font=("Arial", 12), bg="#f0f5f9").grid(row=2, column=0, padx=10, pady=5)
tk.Entry(form_frame, textvariable=date_var, width=25).grid(row=2, column=1, pady=5)

tk.Button(form_frame, text="Add Expense", command=add_expense, bg="#0078D7", fg="white", width=20).grid(row=3, column=0, columnspan=2, pady=10)

# -------------------- EXPENSE LIST --------------------
tree_frame = tk.Frame(root)
tree_frame.pack(pady=10)

columns = ("ID", "Category", "Amount", "Date")
tree = ttk.Treeview(tree_frame, columns=columns, show="headings", height=10)
for col in columns:
    tree.heading(col, text=col)
    tree.column(col, width=150, anchor='center')
tree.pack()

# -------------------- BUTTONS --------------------
btn_frame = tk.Frame(root, bg="#f0f5f9")
btn_frame.pack(pady=10)

tk.Button(btn_frame, text="Refresh", command=load_expenses, bg="#34a853", fg="white", width=15).grid(row=0, column=0, padx=10)
tk.Button(btn_frame, text="Show Statistics", command=show_statistics, bg="#fbbc05", fg="black", width=15).grid(row=0, column=1, padx=10)
tk.Button(btn_frame, text="Exit", command=root.quit, bg="#ea4335", fg="white", width=15).grid(row=0, column=2, padx=10)

# -------------------- INITIALIZE --------------------
init_db()
load_expenses()
root.mainloop()
