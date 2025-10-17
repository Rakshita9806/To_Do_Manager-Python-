import tkinter as tk
from tkinter import ttk, messagebox
from datetime import datetime
import json
import os

# File to store tasks
TASK_FILE = "tasks.json"

# Load tasks from file
def load_tasks():
    if os.path.exists(TASK_FILE):
        with open(TASK_FILE, "r") as f:
            return json.load(f)
    return []

# Save tasks to file
def save_tasks():
    with open(TASK_FILE, "w") as f:
        json.dump(tasks, f, indent=4)

# Add a new task
def add_task():
    task_name = task_entry.get().strip()
    category = category_entry.get().strip()
    priority = priority_combo.get()
    due_date = due_entry.get().strip()
    if not task_name:
        messagebox.showwarning("Input Error", "Task name cannot be empty")
        return
    task = {
        "name": task_name,
        "category": category,
        "priority": priority,
        "due": due_date,
        "completed": False,
        "created": datetime.now().strftime("%Y-%m-%d %H:%M")
    }
    tasks.append(task)
    save_tasks()
    refresh_tasks()
    task_entry.delete(0, tk.END)
    category_entry.delete(0, tk.END)
    due_entry.delete(0, tk.END)

# Edit selected task
def edit_task():
    selected = task_tree.selection()
    if not selected:
        messagebox.showwarning("Select Task", "Please select a task to edit")
        return
    index = int(selected[0])
    task = tasks[index]
    edit_window = tk.Toplevel(root)
    edit_window.title("Edit Task")
    tk.Label(edit_window, text="Task Name").grid(row=0, column=0)
    name_entry = tk.Entry(edit_window, width=30)
    name_entry.grid(row=0, column=1)
    name_entry.insert(0, task["name"])
    tk.Label(edit_window, text="Category").grid(row=1, column=0)
    cat_entry = tk.Entry(edit_window, width=30)
    cat_entry.grid(row=1, column=1)
    cat_entry.insert(0, task["category"])
    tk.Label(edit_window, text="Priority").grid(row=2, column=0)
    prio_combo = ttk.Combobox(edit_window, values=["Low","Medium","High"], state="readonly")
    prio_combo.grid(row=2, column=1)
    prio_combo.set(task["priority"])
    tk.Label(edit_window, text="Due Date (YYYY-MM-DD)").grid(row=3, column=0)
    due_ent = tk.Entry(edit_window, width=30)
    due_ent.grid(row=3, column=1)
    due_ent.insert(0, task["due"])
    
    def save_edit():
        task["name"] = name_entry.get().strip()
        task["category"] = cat_entry.get().strip()
        task["priority"] = prio_combo.get()
        task["due"] = due_ent.get().strip()
        save_tasks()
        refresh_tasks()
        edit_window.destroy()
    
    tk.Button(edit_window, text="Save", command=save_edit).grid(row=4, column=0, columnspan=2, pady=5)

# Delete selected task
def delete_task():
    selected = task_tree.selection()
    if not selected:
        messagebox.showwarning("Select Task", "Please select a task to delete")
        return
    index = int(selected[0])
    task = tasks[index]
    if messagebox.askyesno("Confirm Delete", f"Delete task '{task['name']}'?"):
        tasks.pop(index)
        save_tasks()
        refresh_tasks()

# Toggle task completion
def toggle_complete(event):
    selected = task_tree.selection()
    if selected:
        index = int(selected[0])
        tasks[index]["completed"] = not tasks[index]["completed"]
        save_tasks()
        refresh_tasks()

# Filter tasks by search
def filter_tasks(event=None):
    query = search_entry.get().lower()
    refresh_tasks(query)

# Refresh task tree
def refresh_tasks(filter_query=""):
    for item in task_tree.get_children():
        task_tree.delete(item)
    for i, task in enumerate(tasks):
        if filter_query and filter_query not in task["name"].lower() and filter_query not in task["category"].lower():
            continue
        status = "✓" if task["completed"] else ""
        task_tree.insert("", "end", iid=i, values=(task["name"], task["category"], task["priority"], task["due"], status))
    update_stats()

# Update stats labels
def update_stats():
    total = len(tasks)
    completed = sum(1 for t in tasks if t["completed"])
    pending = total - completed
    stats_label.config(text=f"Total: {total} | Completed: {completed} | Pending: {pending}")

# Sort tasks by priority
def sort_priority():
    priority_order = {"High": 0, "Medium": 1, "Low": 2, "": 3}
    tasks.sort(key=lambda t: priority_order.get(t["priority"], 3))
    refresh_tasks()

# Sort tasks by due date
def sort_due():
    def parse_due(d):
        try: return datetime.strptime(d, "%Y-%m-%d")
        except: return datetime.max
    tasks.sort(key=lambda t: parse_due(t["due"]))
    refresh_tasks()

# Initialize GUI
root = tk.Tk()
root.title("To-Do List Manager")
root.geometry("800x500")

# Task input frame
input_frame = tk.Frame(root)
input_frame.pack(pady=10, fill="x")
tk.Label(input_frame, text="Task:").grid(row=0,column=0)
task_entry = tk.Entry(input_frame, width=30)
task_entry.grid(row=0,column=1)
tk.Label(input_frame, text="Category:").grid(row=0,column=2)
category_entry = tk.Entry(input_frame, width=20)
category_entry.grid(row=0,column=3)
tk.Label(input_frame, text="Priority:").grid(row=0,column=4)
priority_combo = ttk.Combobox(input_frame, values=["Low","Medium","High"], state="readonly", width=10)
priority_combo.grid(row=0,column=5)
priority_combo.set("Medium")
tk.Label(input_frame, text="Due (YYYY-MM-DD):").grid(row=0,column=6)
due_entry = tk.Entry(input_frame, width=15)
due_entry.grid(row=0,column=7)
tk.Button(input_frame, text="Add Task", command=add_task).grid(row=0,column=8,padx=5)

# Search and sort frame
search_frame = tk.Frame(root)
search_frame.pack(pady=5, fill="x")
tk.Label(search_frame, text="Search:").pack(side="left")
search_entry = tk.Entry(search_frame)
search_entry.pack(side="left", padx=5)
search_entry.bind("<KeyRelease>", filter_tasks)
tk.Button(search_frame, text="Sort by Priority", command=sort_priority).pack(side="left", padx=5)
tk.Button(search_frame, text="Sort by Due Date", command=sort_due).pack(side="left", padx=5)

# Task tree
columns = ("Task","Category","Priority","Due","Status")
task_tree = ttk.Treeview(root, columns=columns, show="headings", selectmode="browse")
for col in columns:
    task_tree.heading(col, text=col)
task_tree.pack(pady=10, fill="both", expand=True)
task_tree.bind("<Double-1>", toggle_complete)

# Action buttons
action_frame = tk.Frame(root)
action_frame.pack(pady=5)
tk.Button(action_frame, text="Edit Selected", command=edit_task).pack(side="left", padx=5)
tk.Button(action_frame, text="Delete Selected", command=delete_task).pack(side="left", padx=5)

# Stats label
stats_label = tk.Label(root, text="")
stats_label.pack(pady=5)

# Load tasks and display
tasks = load_tasks()
refresh_tasks()

# Run main loop
root.mainloop()
