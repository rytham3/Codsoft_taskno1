import json
import os
import time
import tkinter as tk
from tkinter import messagebox, simpledialog
from tkinter import ttk


TASKS_FILE = os.path.join(os.path.dirname(__file__), "tasks.json")


class TaskStore:
    """Simple JSON-backed task store."""

    def __init__(self, file_path: str) -> None:
        self.file_path = file_path
        self.tasks = []  # type: list[dict]
        self._load()

    def _load(self) -> None:
        if not os.path.exists(self.file_path):
            self._save()
            return
        try:
            with open(self.file_path, "r", encoding="utf-8") as f:
                self.tasks = json.load(f)
            if not isinstance(self.tasks, list):
                self.tasks = []
        except Exception:
            # Corrupt or unreadable file; reset
            self.tasks = []
            self._save()

    def _save(self) -> None:
        try:
            with open(self.file_path, "w", encoding="utf-8") as f:
                json.dump(self.tasks, f, ensure_ascii=False, indent=2)
        except Exception as exc:
            messagebox.showerror("Save Error", f"Could not save tasks: {exc}")

    def add_task(self, title: str) -> dict:
        new_task = {
            "id": str(int(time.time() * 1000)),
            "title": title.strip(),
            "completed": False,
            "created_at": int(time.time()),
        }
        self.tasks.append(new_task)
        self._save()
        return new_task

    def update_task(self, task_id: str, **updates) -> None:
        for task in self.tasks:
            if task["id"] == task_id:
                task.update(updates)
                break
        self._save()

    def delete_task(self, task_id: str) -> None:
        self.tasks = [t for t in self.tasks if t["id"] != task_id]
        self._save()

    def clear_completed(self) -> None:
        self.tasks = [t for t in self.tasks if not t.get("completed")]
        self._save()


class ToDoApp:
    def __init__(self, root: tk.Tk) -> None:
        self.root = root
        self.root.title("Light To-Do List")
        self.root.geometry("640x480")
        self.root.minsize(520, 380)

        self.store = TaskStore(TASKS_FILE)
        self.current_filter = tk.StringVar(value="all")  # all | active | completed

        self._configure_style()
        self._build_layout()
        self._populate()

    def _configure_style(self) -> None:
        # Light theme palette
        bg = "#ffffff"
        surface = "#f6f8fa"
        outline = "#e5e7eb"
        text = "#111827"
        subtle_text = "#6b7280"
        accent = "#3b82f6"  # light blue

        self.root.configure(bg=bg)
        style = ttk.Style()
        # Use default theme as base, then override
        try:
            style.theme_use("clam")
        except tk.TclError:
            pass

        style.configure("TFrame", background=bg)
        style.configure("Card.TFrame", background=surface, relief="flat")
        style.configure(
            "TLabel", background=bg, foreground=text
        )
        style.configure(
            "Header.TLabel", background=bg, foreground=text, font=("Segoe UI", 16, "bold")
        )
        style.configure(
            "Subtle.TLabel", background=bg, foreground=subtle_text
        )
        style.configure(
            "TButton", background=surface, foreground=text, bordercolor=outline, focusthickness=3
        )
        style.map(
            "TButton",
            background=[("active", "#eef2ff")],
            foreground=[("disabled", subtle_text)],
        )
        style.configure(
            "Accent.TButton",
            background=accent,
            foreground="#ffffff",
            borderwidth=0,
            padding=(12, 6),
        )
        style.map(
            "Accent.TButton",
            background=[("active", "#2563eb")],
        )
        style.configure("TEntry", fieldbackground="#ffffff", bordercolor=outline)

        # Treeview styles
        style.configure(
            "Light.Treeview",
            background="#ffffff",
            fieldbackground="#ffffff",
            foreground=text,
            rowheight=28,
            bordercolor=outline,
            borderwidth=1,
        )
        style.configure(
            "Light.Treeview.Heading",
            background=surface,
            foreground=text,
            relief="flat",
        )
        style.map("Light.Treeview", background=[("selected", "#e0e7ff")])

    def _build_layout(self) -> None:
        # Header
        header = ttk.Frame(self.root)
        header.pack(fill="x", padx=16, pady=(16, 8))

        title = ttk.Label(header, text="Your To-Do List", style="Header.TLabel")
        title.pack(side="left")

        # Input row
        input_card = ttk.Frame(self.root, style="Card.TFrame")
        input_card.pack(fill="x", padx=16, pady=(0, 12))

        self.new_task_var = tk.StringVar()
        entry = ttk.Entry(input_card, textvariable=self.new_task_var)
        entry.pack(side="left", fill="x", expand=True, padx=(12, 8), pady=12)
        entry.bind("<Return>", lambda _e: self._on_add())

        add_btn = ttk.Button(input_card, text="Add Task", style="Accent.TButton", command=self._on_add)
        add_btn.pack(side="left", padx=(0, 12), pady=12)

        # Actions row
        actions = ttk.Frame(self.root)
        actions.pack(fill="x", padx=16, pady=(0, 8))

        self.filter_all = ttk.Radiobutton(actions, text="All", value="all", variable=self.current_filter, command=self._populate)
        self.filter_active = ttk.Radiobutton(actions, text="Active", value="active", variable=self.current_filter, command=self._populate)
        self.filter_completed = ttk.Radiobutton(actions, text="Completed", value="completed", variable=self.current_filter, command=self._populate)
        self.filter_all.pack(side="left")
        self.filter_active.pack(side="left", padx=(8, 0))
        self.filter_completed.pack(side="left", padx=(8, 0))

        ttk.Label(actions, text=" ").pack(side="left", padx=8)  # spacer

        self.btn_toggle = ttk.Button(actions, text="Toggle Complete", command=self._on_toggle)
        self.btn_edit = ttk.Button(actions, text="Edit", command=self._on_edit)
        self.btn_delete = ttk.Button(actions, text="Delete", command=self._on_delete)
        self.btn_clear_completed = ttk.Button(actions, text="Clear Completed", command=self._on_clear_completed)
        for b in (self.btn_toggle, self.btn_edit, self.btn_delete, self.btn_clear_completed):
            b.pack(side="left", padx=(0, 8))

        # Treeview container
        table_card = ttk.Frame(self.root, style="Card.TFrame")
        table_card.pack(fill="both", expand=True, padx=16, pady=(0, 16))

        columns = ("task", "status")
        self.tree = ttk.Treeview(table_card, columns=columns, show="headings", style="Light.Treeview")
        self.tree.heading("task", text="Task")
        self.tree.heading("status", text="Status")
        self.tree.column("task", width=420, anchor="w")
        self.tree.column("status", width=120, anchor="center")

        vsb = ttk.Scrollbar(table_card, orient="vertical", command=self.tree.yview)
        self.tree.configure(yscroll=vsb.set)

        self.tree.pack(side="left", fill="both", expand=True, padx=(12, 0), pady=12)
        vsb.pack(side="left", fill="y", padx=(0, 12), pady=12)

        self.tree.bind("<Double-1>", lambda _e: self._on_toggle())
        self.tree.bind("<Return>", lambda _e: self._on_edit())

        # Status bar
        self.status_var = tk.StringVar(value="")
        status = ttk.Label(self.root, textvariable=self.status_var, style="Subtle.TLabel")
        status.pack(anchor="w", padx=16, pady=(0, 12))

    def _populate(self) -> None:
        self.tree.delete(*self.tree.get_children())

        filter_value = self.current_filter.get()
        tasks = self.store.tasks
        if filter_value == "active":
            tasks = [t for t in tasks if not t.get("completed")]
        elif filter_value == "completed":
            tasks = [t for t in tasks if t.get("completed")]

        for task in tasks:
            status = "Done" if task.get("completed") else "Active"
            iid = task["id"]
            self.tree.insert("", "end", iid=iid, values=(task["title"], status))

        total = len(self.store.tasks)
        remaining = len([t for t in self.store.tasks if not t.get("completed")])
        self.status_var.set(f"{remaining} of {total} tasks remaining")

    def _get_selected_task_id(self) -> str | None:
        selection = self.tree.selection()
        if not selection:
            return None
        return selection[0]

    def _on_add(self) -> None:
        title = self.new_task_var.get().strip()
        if not title:
            title = simpledialog.askstring("Add Task", "Task title:")
            if title is None:
                return
            title = title.strip()
        if not title:
            messagebox.showinfo("Empty Task", "Please enter a task title.")
            return
        self.store.add_task(title)
        self.new_task_var.set("")
        self._populate()

    def _on_edit(self) -> None:
        task_id = self._get_selected_task_id()
        if not task_id:
            messagebox.showinfo("No Selection", "Please select a task to edit.")
            return
        existing = next((t for t in self.store.tasks if t["id"] == task_id), None)
        if not existing:
            return
        new_title = simpledialog.askstring("Edit Task", "Update title:", initialvalue=existing.get("title", ""))
        if new_title is None:
            return
        new_title = new_title.strip()
        if not new_title:
            messagebox.showinfo("Empty Title", "Task title cannot be empty.")
            return
        self.store.update_task(task_id, title=new_title)
        self._populate()

    def _on_toggle(self) -> None:
        task_id = self._get_selected_task_id()
        if not task_id:
            messagebox.showinfo("No Selection", "Please select a task to toggle.")
            return
        existing = next((t for t in self.store.tasks if t["id"] == task_id), None)
        if not existing:
            return
        self.store.update_task(task_id, completed=not existing.get("completed", False))
        self._populate()

    def _on_delete(self) -> None:
        task_id = self._get_selected_task_id()
        if not task_id:
            messagebox.showinfo("No Selection", "Please select a task to delete.")
            return
        confirm = messagebox.askyesno("Delete Task", "Are you sure you want to delete this task?")
        if not confirm:
            return
        self.store.delete_task(task_id)
        self._populate()

    def _on_clear_completed(self) -> None:
        if not any(t.get("completed") for t in self.store.tasks):
            messagebox.showinfo("Nothing to clear", "There are no completed tasks.")
            return
        confirm = messagebox.askyesno("Clear Completed", "Remove all completed tasks?")
        if not confirm:
            return
        self.store.clear_completed()
        self._populate()


def main() -> None:
    root = tk.Tk()
    app = ToDoApp(root)
    root.mainloop()


if __name__ == "__main__":
    main()


