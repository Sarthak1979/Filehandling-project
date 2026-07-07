from datetime import datetime
from pathlib import Path
import tkinter as tk
from tkinter import messagebox, simpledialog, ttk


APP_ROOT = Path.cwd()
ACCENT = "#0f766e"
ACCENT_DARK = "#115e59"
BG = "#f4f7f6"
PANEL = "#ffffff"
TEXT = "#1f2937"
MUTED = "#6b7280"
BORDER = "#d7dedb"
DANGER = "#dc2626"


class FileHandlingApp(tk.Tk):
    def __init__(self):
        super().__init__()
        self.title("File Handling Studio")
        self.geometry("980x620")
        self.minsize(860, 540)
        self.configure(bg=BG)

        self.selected_path = None
        self.files = []

        self._setup_style()
        self._build_layout()
        self.refresh_files()

    def _setup_style(self):
        style = ttk.Style(self)
        style.theme_use("clam")
        style.configure(
            "Treeview",
            background=PANEL,
            foreground=TEXT,
            fieldbackground=PANEL,
            borderwidth=0,
            rowheight=34,
            font=("Segoe UI", 10),
        )
        style.map("Treeview", background=[("selected", "#ccfbf1")], foreground=[("selected", TEXT)])
        style.configure("Treeview.Heading", font=("Segoe UI Semibold", 10), foreground=TEXT)

    def _build_layout(self):
        self.columnconfigure(0, weight=1)
        self.rowconfigure(1, weight=1)

        header = tk.Frame(self, bg=ACCENT, height=96)
        header.grid(row=0, column=0, sticky="ew")
        header.grid_propagate(False)
        header.columnconfigure(0, weight=1)

        title_block = tk.Frame(header, bg=ACCENT)
        title_block.grid(row=0, column=0, sticky="w", padx=28, pady=18)

        tk.Label(
            title_block,
            text="File Handling Studio",
            bg=ACCENT,
            fg="white",
            font=("Segoe UI Semibold", 24),
        ).pack(anchor="w")
        tk.Label(
            title_block,
            text=f"Workspace: {APP_ROOT}",
            bg=ACCENT,
            fg="#d1faf3",
            font=("Segoe UI", 10),
        ).pack(anchor="w", pady=(4, 0))

        content = tk.Frame(self, bg=BG)
        content.grid(row=1, column=0, sticky="nsew", padx=22, pady=22)
        content.columnconfigure(0, minsize=330, weight=1)
        content.columnconfigure(1, weight=2)
        content.rowconfigure(0, weight=1)

        browser = self._panel(content)
        browser.grid(row=0, column=0, sticky="nsew", padx=(0, 14))
        browser.rowconfigure(2, weight=1)
        browser.columnconfigure(0, weight=1)

        tk.Label(
            browser,
            text="Files",
            bg=PANEL,
            fg=TEXT,
            font=("Segoe UI Semibold", 15),
        ).grid(row=0, column=0, sticky="w", padx=18, pady=(16, 2))

        search_frame = tk.Frame(browser, bg=PANEL)
        search_frame.grid(row=1, column=0, sticky="ew", padx=18, pady=(10, 12))
        search_frame.columnconfigure(0, weight=1)

        self.search_var = tk.StringVar()
        self.search_var.trace_add("write", lambda *_: self._render_file_list())
        tk.Entry(
            search_frame,
            textvariable=self.search_var,
            bd=0,
            relief="flat",
            bg="#eef5f3",
            fg=TEXT,
            insertbackground=ACCENT,
            font=("Segoe UI", 10),
        ).grid(row=0, column=0, sticky="ew", ipady=9)

        table_frame = tk.Frame(browser, bg=PANEL)
        table_frame.grid(row=2, column=0, sticky="nsew", padx=18)
        table_frame.rowconfigure(0, weight=1)
        table_frame.columnconfigure(0, weight=1)

        self.file_tree = ttk.Treeview(table_frame, columns=("size",), show="tree headings", selectmode="browse")
        self.file_tree.heading("#0", text="Name")
        self.file_tree.heading("size", text="Size")
        self.file_tree.column("#0", width=220, minwidth=160)
        self.file_tree.column("size", width=80, minwidth=70, anchor="e")
        self.file_tree.grid(row=0, column=0, sticky="nsew")
        self.file_tree.bind("<<TreeviewSelect>>", self.on_file_selected)

        scrollbar = ttk.Scrollbar(table_frame, orient="vertical", command=self.file_tree.yview)
        scrollbar.grid(row=0, column=1, sticky="ns")
        self.file_tree.configure(yscrollcommand=scrollbar.set)

        browser_actions = tk.Frame(browser, bg=PANEL)
        browser_actions.grid(row=3, column=0, sticky="ew", padx=18, pady=18)
        browser_actions.columnconfigure((0, 1), weight=1)

        self._button(browser_actions, "New File", self.create_file).grid(row=0, column=0, sticky="ew", padx=(0, 6))
        self._button(browser_actions, "Refresh", self.refresh_files, secondary=True).grid(
            row=0, column=1, sticky="ew", padx=(6, 0)
        )

        editor = self._panel(content)
        editor.grid(row=0, column=1, sticky="nsew")
        editor.rowconfigure(2, weight=1)
        editor.columnconfigure(0, weight=1)

        editor_header = tk.Frame(editor, bg=PANEL)
        editor_header.grid(row=0, column=0, sticky="ew", padx=20, pady=(16, 10))
        editor_header.columnconfigure(0, weight=1)

        self.file_name_label = tk.Label(
            editor_header,
            text="Select a file",
            bg=PANEL,
            fg=TEXT,
            font=("Segoe UI Semibold", 16),
            anchor="w",
        )
        self.file_name_label.grid(row=0, column=0, sticky="ew")

        self.file_meta_label = tk.Label(
            editor_header,
            text="Choose a file from the list or create a new one.",
            bg=PANEL,
            fg=MUTED,
            font=("Segoe UI", 10),
            anchor="w",
        )
        self.file_meta_label.grid(row=1, column=0, sticky="ew", pady=(4, 0))

        action_bar = tk.Frame(editor, bg=PANEL)
        action_bar.grid(row=1, column=0, sticky="ew", padx=20, pady=(0, 12))
        action_bar.columnconfigure((0, 1, 2), weight=1)

        self.save_btn = self._button(action_bar, "Save", self.save_file)
        self.save_btn.grid(row=0, column=0, sticky="ew", padx=(0, 8))
        self.rename_btn = self._button(action_bar, "Rename", self.rename_file, secondary=True)
        self.rename_btn.grid(row=0, column=1, sticky="ew", padx=8)
        self.delete_btn = self._button(action_bar, "Delete", self.delete_file, danger=True)
        self.delete_btn.grid(row=0, column=2, sticky="ew", padx=(8, 0))

        text_shell = tk.Frame(editor, bg="#edf3f1", highlightthickness=1, highlightbackground=BORDER)
        text_shell.grid(row=2, column=0, sticky="nsew", padx=20, pady=(0, 18))
        text_shell.rowconfigure(0, weight=1)
        text_shell.columnconfigure(0, weight=1)

        self.editor_text = tk.Text(
            text_shell,
            wrap="word",
            undo=True,
            bd=0,
            bg="#fbfefd",
            fg=TEXT,
            insertbackground=ACCENT,
            selectbackground="#99f6e4",
            font=("Consolas", 11),
            padx=14,
            pady=14,
        )
        self.editor_text.grid(row=0, column=0, sticky="nsew", padx=1, pady=1)

        text_scroll = ttk.Scrollbar(text_shell, orient="vertical", command=self.editor_text.yview)
        text_scroll.grid(row=0, column=1, sticky="ns")
        self.editor_text.configure(yscrollcommand=text_scroll.set)
        self._set_editor_state(False)

    def _panel(self, parent):
        return tk.Frame(parent, bg=PANEL, highlightbackground=BORDER, highlightthickness=1)

    def _button(self, parent, text, command, secondary=False, danger=False):
        bg = ACCENT
        active_bg = ACCENT_DARK
        fg = "white"

        if secondary:
            bg = "#e7f4f1"
            active_bg = "#d0ebe5"
            fg = ACCENT_DARK
        if danger:
            bg = "#fee2e2"
            active_bg = "#fecaca"
            fg = DANGER

        return tk.Button(
            parent,
            text=text,
            command=command,
            bg=bg,
            fg=fg,
            activebackground=active_bg,
            activeforeground=fg,
            bd=0,
            cursor="hand2",
            font=("Segoe UI Semibold", 10),
            padx=12,
            pady=10,
            relief="flat",
        )

    def _set_editor_state(self, enabled):
        state = "normal" if enabled else "disabled"
        self.editor_text.configure(state=state)
        for button in (self.save_btn, self.rename_btn, self.delete_btn):
            button.configure(state=state)

    def refresh_files(self):
        self.files = sorted(
            [path for path in APP_ROOT.rglob("*") if path.is_file() and not self._is_hidden_project_file(path)],
            key=lambda path: str(path.relative_to(APP_ROOT)).lower(),
        )
        self._render_file_list()

        if self.selected_path and not self.selected_path.exists():
            self.clear_editor()

    def _render_file_list(self):
        search = self.search_var.get().strip().lower() if hasattr(self, "search_var") else ""
        self.file_tree.delete(*self.file_tree.get_children())

        for path in self.files:
            relative = path.relative_to(APP_ROOT)
            if search and search not in str(relative).lower():
                continue
            self.file_tree.insert("", "end", iid=str(path), text=str(relative), values=(self._format_size(path),))

    def _format_size(self, path):
        size = path.stat().st_size
        if size < 1024:
            return f"{size} B"
        if size < 1024 * 1024:
            return f"{size / 1024:.1f} KB"
        return f"{size / (1024 * 1024):.1f} MB"

    def on_file_selected(self, _event=None):
        selection = self.file_tree.selection()
        if not selection:
            return

        path = Path(selection[0])
        if not path.exists() or not path.is_file():
            messagebox.showerror("Missing file", "This file is no longer available.")
            self.refresh_files()
            return

        self.selected_path = path
        self.file_name_label.configure(text=str(path.relative_to(APP_ROOT)))
        updated_at = datetime.fromtimestamp(path.stat().st_mtime).strftime("%d %b %Y, %I:%M %p")
        self.file_meta_label.configure(text=f"{self._format_size(path)} | Last updated {updated_at}")
        self._set_editor_state(True)
        self.editor_text.delete("1.0", tk.END)

        try:
            self.editor_text.insert("1.0", path.read_text(encoding="utf-8"))
        except UnicodeDecodeError:
            self.editor_text.insert("1.0", "This file is not a readable text file.")
            self.editor_text.configure(state="disabled")
            self.save_btn.configure(state="disabled")
        except OSError as err:
            messagebox.showerror("Read failed", f"Could not read this file:\n{err}")

    def create_file(self):
        name = simpledialog.askstring("New file", "Enter a file name:", parent=self)
        if not name:
            return

        path = self._safe_path(name)
        if path is None:
            return
        if path.exists():
            messagebox.showwarning("Already exists", "A file with that name already exists.")
            return

        try:
            path.parent.mkdir(parents=True, exist_ok=True)
            path.write_text("", encoding="utf-8")
        except OSError as err:
            messagebox.showerror("Create failed", f"Could not create this file:\n{err}")
            return

        self.refresh_files()
        self._select_path(path)

    def save_file(self):
        if not self.selected_path:
            return

        try:
            self.selected_path.write_text(self.editor_text.get("1.0", "end-1c"), encoding="utf-8")
        except OSError as err:
            messagebox.showerror("Save failed", f"Could not save this file:\n{err}")
            return

        self.refresh_files()
        messagebox.showinfo("Saved", "File saved successfully.")

    def rename_file(self):
        if not self.selected_path:
            return

        current_name = str(self.selected_path.relative_to(APP_ROOT))
        new_name = simpledialog.askstring("Rename file", "Enter the new file name:", initialvalue=current_name, parent=self)
        if not new_name or new_name == current_name:
            return

        new_path = self._safe_path(new_name)
        if new_path is None:
            return
        if new_path.exists():
            messagebox.showwarning("Already exists", "A file with that name already exists.")
            return

        try:
            new_path.parent.mkdir(parents=True, exist_ok=True)
            self.selected_path.rename(new_path)
        except OSError as err:
            messagebox.showerror("Rename failed", f"Could not rename this file:\n{err}")
            return

        self.selected_path = new_path
        self.refresh_files()
        self._select_path(new_path)

    def delete_file(self):
        if not self.selected_path:
            return

        relative = self.selected_path.relative_to(APP_ROOT)
        confirmed = messagebox.askyesno("Delete file", f"Delete '{relative}'? This cannot be undone.")
        if not confirmed:
            return

        try:
            self.selected_path.unlink()
        except OSError as err:
            messagebox.showerror("Delete failed", f"Could not delete this file:\n{err}")
            return

        self.refresh_files()
        self.clear_editor()

    def clear_editor(self):
        self.selected_path = None
        self.file_name_label.configure(text="Select a file")
        self.file_meta_label.configure(text="Choose a file from the list or create a new one.")
        self.editor_text.configure(state="normal")
        self.editor_text.delete("1.0", tk.END)
        self._set_editor_state(False)

    def _select_path(self, path):
        path_id = str(path)
        if self.file_tree.exists(path_id):
            self.file_tree.selection_set(path_id)
            self.file_tree.focus(path_id)
            self.file_tree.see(path_id)
            self.on_file_selected()

    def _safe_path(self, name):
        try:
            path = (APP_ROOT / name).resolve()
            path.relative_to(APP_ROOT.resolve())
        except ValueError:
            messagebox.showerror("Invalid path", "Please choose a file inside this project folder.")
            return None

        if path.name.strip() == "":
            messagebox.showerror("Invalid name", "Please enter a valid file name.")
            return None

        return path

    def _is_hidden_project_file(self, path):
        hidden_parts = {".git", ".venv", "__pycache__", ".pytest_cache"}
        return any(part in hidden_parts for part in path.relative_to(APP_ROOT).parts)


if __name__ == "__main__":
    app = FileHandlingApp()
    app.mainloop()
