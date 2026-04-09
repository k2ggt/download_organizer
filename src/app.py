import os
import shutil
import json
from pathlib import Path
from datetime import datetime
import tkinter as tk
from tkinter import ttk, filedialog, messagebox

APP_NAME = "Smart Download Organizer"
CONFIG_FILE = "config.json"
LOG_DIR = "logs"

CATEGORY_RULES = {
    "Images": {".jpg", ".jpeg", ".png", ".gif", ".bmp", ".webp", ".svg"},
    "Documents": {".pdf", ".doc", ".docx", ".hwp", ".txt", ".ppt", ".pptx", ".xls", ".xlsx", ".csv"},
    "Archives": {".zip", ".rar", ".7z", ".tar", ".gz"},
    "Executables": {".exe", ".msi", ".bat"},
    "Code": {".py", ".cpp", ".c", ".h", ".hpp", ".js", ".ts", ".java", ".cs", ".html", ".css", ".json", ".xml", ".ipynb"},
    "Media": {".mp4", ".mkv", ".avi", ".mov", ".mp3", ".wav", ".flac"},
}
IGNORE_DIRS = set(CATEGORY_RULES.keys()) | {"Others", LOG_DIR}

PALETTE = {
    "bg": "#f4f7fb",
    "panel": "#ffffff",
    "panel_alt": "#eef4ff",
    "text": "#18212f",
    "muted": "#627089",
    "accent": "#4f7cff",
    "accent_dark": "#315ad4",
    "success": "#11875d",
    "border": "#d9e2f2",
    "tree_bg": "#fbfcff",
    "tree_alt": "#f1f5ff",
}


def default_downloads_dir() -> str:
    home = Path.home()
    downloads = home / "Downloads"
    return str(downloads if downloads.exists() else home)


def now_str():
    return datetime.now().strftime("%Y-%m-%d %H:%M:%S")


class DownloadOrganizerApp:
    def __init__(self, root: tk.Tk):
        self.root = root
        self.root.title(APP_NAME)
        self.root.geometry("1180x740")
        self.root.minsize(1040, 660)
        self.root.configure(bg=PALETTE["bg"])

        self.folder_var = tk.StringVar(value=default_downloads_dir())
        self.mode_var = tk.StringVar(value="category")
        self.include_subfolders_var = tk.BooleanVar(value=False)
        self.skip_large_var = tk.BooleanVar(value=False)
        self.large_mb_var = tk.StringVar(value="500")
        self.duplicates_var = tk.StringVar(value="rename")
        self.last_preview = []

        self.icon_ref = None
        self.setup_style()
        self.setup_icon()
        self.setup_ui()
        self.load_config()

    def setup_style(self):
        style = ttk.Style()
        try:
            style.theme_use("clam")
        except Exception:
            pass

        self.root.option_add("*Font", "{Segoe UI} 10")
        style.configure("App.TFrame", background=PALETTE["bg"])
        style.configure("Card.TFrame", background=PALETTE["panel"], relief="flat")
        style.configure("Panel.TLabelframe", background=PALETTE["panel"], borderwidth=1, relief="solid")
        style.configure("Panel.TLabelframe.Label", background=PALETTE["panel"], foreground=PALETTE["text"], font=("Segoe UI", 10, "bold"))
        style.configure("Title.TLabel", background=PALETTE["bg"], foreground=PALETTE["text"], font=("Segoe UI", 20, "bold"))
        style.configure("SubTitle.TLabel", background=PALETTE["bg"], foreground=PALETTE["muted"], font=("Segoe UI", 10))
        style.configure("Status.TLabel", background=PALETTE["panel_alt"], foreground=PALETTE["text"], font=("Segoe UI", 10, "bold"))
        style.configure("Small.TLabel", background=PALETTE["panel"], foreground=PALETTE["muted"], font=("Segoe UI", 9))
        style.configure("TLabel", background=PALETTE["panel"], foreground=PALETTE["text"])
        style.configure("TCheckbutton", background=PALETTE["panel"], foreground=PALETTE["text"])
        style.configure("TRadiobutton", background=PALETTE["panel"], foreground=PALETTE["text"])
        style.configure("TEntry", fieldbackground="#ffffff", bordercolor=PALETTE["border"], lightcolor=PALETTE["border"], darkcolor=PALETTE["border"], padding=6)
        style.configure("TCombobox", fieldbackground="#ffffff", bordercolor=PALETTE["border"], lightcolor=PALETTE["border"], darkcolor=PALETTE["border"], padding=4)

        style.configure(
            "Accent.TButton",
            font=("Segoe UI", 10, "bold"),
            foreground="#ffffff",
            background=PALETTE["accent"],
            borderwidth=0,
            padding=(12, 10),
        )
        style.map("Accent.TButton", background=[("active", PALETTE["accent_dark"]), ("pressed", PALETTE["accent_dark"])])
        style.configure(
            "Soft.TButton",
            font=("Segoe UI", 10),
            foreground=PALETTE["text"],
            background="#edf2ff",
            borderwidth=0,
            padding=(12, 10),
        )
        style.map("Soft.TButton", background=[("active", "#dfe8ff"), ("pressed", "#d7e2ff")])

        style.configure(
            "Treeview",
            background=PALETTE["tree_bg"],
            fieldbackground=PALETTE["tree_bg"],
            foreground=PALETTE["text"],
            rowheight=28,
            bordercolor=PALETTE["border"],
            lightcolor=PALETTE["border"],
            darkcolor=PALETTE["border"],
        )
        style.map("Treeview", background=[("selected", "#dce7ff")], foreground=[("selected", PALETTE["text"])])
        style.configure("Treeview.Heading", background="#e8efff", foreground=PALETTE["text"], font=("Segoe UI", 10, "bold"), relief="flat")
        style.map("Treeview.Heading", background=[("active", "#d9e4ff")])
        style.configure("Vertical.TScrollbar", background="#e9eef9", troughcolor="#f6f8fc", bordercolor=PALETTE["border"], arrowcolor=PALETTE["muted"])

    def setup_icon(self):
        icon_path = Path(__file__).resolve().parent / "assets" / "organizer_icon.png"
        if icon_path.exists():
            try:
                self.icon_ref = tk.PhotoImage(file=str(icon_path))
                self.root.iconphoto(True, self.icon_ref)
            except Exception:
                self.icon_ref = None

    def setup_ui(self):
        self.root.columnconfigure(1, weight=1)
        self.root.rowconfigure(1, weight=1)

        header = ttk.Frame(self.root, style="App.TFrame", padding=(18, 18, 18, 8))
        header.grid(row=0, column=0, columnspan=2, sticky="ew")
        header.columnconfigure(1, weight=1)

        badge = tk.Canvas(header, width=52, height=52, bg=PALETTE["bg"], highlightthickness=0)
        badge.grid(row=0, column=0, rowspan=2, sticky="w", padx=(0, 12))
        badge.create_oval(4, 4, 48, 48, fill=PALETTE["accent"], outline="")
        badge.create_text(26, 26, text="↓", fill="white", font=("Segoe UI Symbol", 22, "bold"))

        ttk.Label(header, text="SortFlow Download Organizer", style="Title.TLabel").grid(row=0, column=1, sticky="w")
        ttk.Label(
            header,
            text="Preview and organize cluttered download folders by type and date without changing the core files manually.",
            style="SubTitle.TLabel",
        ).grid(row=1, column=1, sticky="w")

        content_left = ttk.Frame(self.root, style="App.TFrame", padding=(18, 6, 10, 18))
        content_left.grid(row=1, column=0, sticky="nsw")
        content_right = ttk.Frame(self.root, style="App.TFrame", padding=(8, 6, 18, 18))
        content_right.grid(row=1, column=1, sticky="nsew")
        content_right.columnconfigure(0, weight=1)
        content_right.rowconfigure(2, weight=1)

        top_stats = ttk.Frame(content_left, style="Card.TFrame", padding=12)
        top_stats.grid(row=0, column=0, sticky="ew", pady=(0, 12))
        ttk.Label(top_stats, text="Quick setup", font=("Segoe UI", 11, "bold"), background=PALETTE["panel"], foreground=PALETTE["text"]).grid(row=0, column=0, sticky="w")
        ttk.Label(top_stats, text="Choose a folder, generate a preview, then organize in one click.", style="Small.TLabel").grid(row=1, column=0, sticky="w", pady=(4, 0))

        folder_frame = ttk.LabelFrame(content_left, text="Target Folder", style="Panel.TLabelframe", padding=12)
        folder_frame.grid(row=1, column=0, sticky="ew")
        folder_frame.columnconfigure(0, weight=1)
        ttk.Entry(folder_frame, textvariable=self.folder_var, width=36).grid(row=0, column=0, sticky="ew")
        ttk.Button(folder_frame, text="Browse", command=self.choose_folder, style="Soft.TButton").grid(row=0, column=1, padx=(8, 0))

        mode_frame = ttk.LabelFrame(content_left, text="Organize Mode", style="Panel.TLabelframe", padding=12)
        mode_frame.grid(row=2, column=0, sticky="ew", pady=(12, 0))
        ttk.Radiobutton(mode_frame, text="By file type", value="category", variable=self.mode_var).grid(row=0, column=0, sticky="w")
        ttk.Radiobutton(mode_frame, text="By year-month", value="month", variable=self.mode_var).grid(row=1, column=0, sticky="w", pady=(6, 0))
        ttk.Radiobutton(mode_frame, text="Type / year-month", value="category_month", variable=self.mode_var).grid(row=2, column=0, sticky="w", pady=(6, 0))

        options = ttk.LabelFrame(content_left, text="Options", style="Panel.TLabelframe", padding=12)
        options.grid(row=3, column=0, sticky="ew", pady=(12, 0))
        ttk.Checkbutton(options, text="Include subfolders", variable=self.include_subfolders_var).grid(row=0, column=0, sticky="w")
        ttk.Checkbutton(options, text="Skip files larger than (MB)", variable=self.skip_large_var).grid(row=1, column=0, sticky="w", pady=(8, 0))
        ttk.Entry(options, textvariable=self.large_mb_var, width=8).grid(row=1, column=1, padx=(8, 0), sticky="w", pady=(8, 0))
        ttk.Label(options, text="Duplicate handling", background=PALETTE["panel"], foreground=PALETTE["text"]).grid(row=2, column=0, pady=(12, 0), sticky="w")
        dup_box = ttk.Combobox(options, textvariable=self.duplicates_var, width=16, state="readonly", values=["rename", "skip", "replace"])
        dup_box.grid(row=3, column=0, sticky="w", pady=(6, 0))
        ttk.Label(options, text="rename: keep both  ·  skip: leave old  ·  replace: overwrite", style="Small.TLabel").grid(row=4, column=0, columnspan=2, sticky="w", pady=(6, 0))

        action = ttk.LabelFrame(content_left, text="Actions", style="Panel.TLabelframe", padding=12)
        action.grid(row=4, column=0, sticky="ew", pady=(12, 0))
        action.columnconfigure(0, weight=1)
        ttk.Button(action, text="Preview", command=self.preview, style="Accent.TButton").grid(row=0, column=0, sticky="ew")
        ttk.Button(action, text="Organize", command=self.organize, style="Soft.TButton").grid(row=1, column=0, sticky="ew", pady=(8, 0))
        ttk.Button(action, text="Open target folder", command=self.open_target_folder, style="Soft.TButton").grid(row=2, column=0, sticky="ew", pady=(8, 0))
        ttk.Button(action, text="Open logs", command=self.open_logs_folder, style="Soft.TButton").grid(row=3, column=0, sticky="ew", pady=(8, 0))

        summary = ttk.LabelFrame(content_left, text="Summary", style="Panel.TLabelframe", padding=12)
        summary.grid(row=5, column=0, sticky="nsew", pady=(12, 0))
        summary.rowconfigure(0, weight=1)
        summary.columnconfigure(0, weight=1)
        self.summary_text = tk.Text(
            summary,
            width=38,
            height=16,
            wrap="word",
            bg="#fbfcff",
            fg=PALETTE["text"],
            relief="flat",
            padx=10,
            pady=10,
            insertbackground=PALETTE["text"],
        )
        self.summary_text.grid(row=0, column=0, sticky="nsew")
        self.summary_text.insert("1.0", "Generate a preview to see where files will move before organizing.")
        self.summary_text.configure(state="disabled")

        status_card = ttk.Frame(content_right, style="Card.TFrame", padding=12)
        status_card.grid(row=0, column=0, sticky="ew", pady=(0, 12))
        status_card.columnconfigure(1, weight=1)
        ttk.Label(status_card, text="Status", font=("Segoe UI", 10, "bold"), background=PALETTE["panel"], foreground=PALETTE["text"]).grid(row=0, column=0, sticky="w", padx=(0, 10))
        self.status_var = tk.StringVar(value="Ready")
        ttk.Label(status_card, textvariable=self.status_var, style="Status.TLabel", padding=(10, 6)).grid(row=0, column=1, sticky="ew")

        hint_card = ttk.Frame(content_right, style="Card.TFrame", padding=(12, 10))
        hint_card.grid(row=1, column=0, sticky="ew", pady=(0, 12))
        ttk.Label(hint_card, text="Preview Results", font=("Segoe UI", 11, "bold"), background=PALETTE["panel"], foreground=PALETTE["text"]).grid(row=0, column=0, sticky="w")
        ttk.Label(hint_card, text="Check the destination path and action before applying changes.", style="Small.TLabel").grid(row=1, column=0, sticky="w", pady=(4, 0))

        table_card = ttk.Frame(content_right, style="Card.TFrame", padding=10)
        table_card.grid(row=2, column=0, sticky="nsew")
        table_card.columnconfigure(0, weight=1)
        table_card.rowconfigure(0, weight=1)

        columns = ("name", "size", "category", "destination", "action")
        self.tree = ttk.Treeview(table_card, columns=columns, show="headings", height=24)
        self.tree.grid(row=0, column=0, sticky="nsew")
        headings = {
            "name": "File",
            "size": "Size",
            "category": "Category",
            "destination": "Destination",
            "action": "Action",
        }
        widths = {"name": 240, "size": 90, "category": 110, "destination": 360, "action": 100}
        for c in columns:
            self.tree.heading(c, text=headings[c])
            self.tree.column(c, width=widths[c], anchor="w")
        self.tree.tag_configure("move", background=PALETTE["tree_bg"])
        self.tree.tag_configure("keep", background=PALETTE["tree_alt"])

        scrollbar = ttk.Scrollbar(table_card, orient="vertical", command=self.tree.yview)
        scrollbar.grid(row=0, column=1, sticky="ns")
        self.tree.configure(yscrollcommand=scrollbar.set)

    def choose_folder(self):
        folder = filedialog.askdirectory(initialdir=self.folder_var.get() or default_downloads_dir())
        if folder:
            self.folder_var.set(folder)

    def set_summary(self, text: str):
        self.summary_text.configure(state="normal")
        self.summary_text.delete("1.0", "end")
        self.summary_text.insert("1.0", text)
        self.summary_text.configure(state="disabled")

    def get_category(self, path: Path) -> str:
        ext = path.suffix.lower()
        for category, exts in CATEGORY_RULES.items():
            if ext in exts:
                return category
        return "Others"

    def iter_files(self, base: Path):
        if self.include_subfolders_var.get():
            iterator = base.rglob("*")
        else:
            iterator = base.iterdir()
        for p in iterator:
            if not p.is_file():
                continue
            if any(part in IGNORE_DIRS for part in p.parts if part != base.name):
                continue
            yield p

    def should_skip_size(self, path: Path) -> bool:
        if not self.skip_large_var.get():
            return False
        try:
            limit_mb = float(self.large_mb_var.get())
        except ValueError:
            limit_mb = 500.0
        return path.stat().st_size > limit_mb * 1024 * 1024

    def build_destination(self, root: Path, file_path: Path) -> Path:
        mode = self.mode_var.get()
        category = self.get_category(file_path)
        mtime = datetime.fromtimestamp(file_path.stat().st_mtime).strftime("%Y-%m")
        if mode == "category":
            return root / category / file_path.name
        if mode == "month":
            return root / mtime / file_path.name
        return root / category / mtime / file_path.name

    def format_size(self, size: int) -> str:
        size = float(size)
        for unit in ["B", "KB", "MB", "GB"]:
            if size < 1024 or unit == "GB":
                return f"{size:.1f} {unit}" if unit != "B" else f"{int(size)} B"
            size /= 1024
        return f"{size:.1f} GB"

    def clear_tree(self):
        for item in self.tree.get_children():
            self.tree.delete(item)

    def preview(self):
        try:
            root = Path(self.folder_var.get()).expanduser()
            if not root.exists():
                messagebox.showerror("Error", "Selected folder does not exist.")
                return
            plans = []
            skipped_large = 0
            for file_path in self.iter_files(root):
                if self.should_skip_size(file_path):
                    skipped_large += 1
                    continue
                dest = self.build_destination(root, file_path)
                category = self.get_category(file_path)
                action = "Move" if dest.resolve() != file_path.resolve() else "Keep"
                plans.append({
                    "source": str(file_path),
                    "destination": str(dest),
                    "file_name": file_path.name,
                    "category": category,
                    "size": file_path.stat().st_size,
                    "action": action,
                })

            self.last_preview = plans
            self.populate_tree(plans)
            total = len(plans)
            move_count = sum(1 for p in plans if p["action"] == "Move")
            category_counts = {}
            for p in plans:
                category_counts[p["category"]] = category_counts.get(p["category"], 0) + 1

            lines = [
                f"Target folder: {root}",
                f"Scanned files: {total}",
                f"Files to move: {move_count}",
                f"Skipped by size option: {skipped_large}",
                "",
                "Category counts:",
            ]
            for k in sorted(category_counts):
                lines.append(f"• {k}: {category_counts[k]}")
            self.set_summary("\n".join(lines))
            self.status_var.set(f"Preview ready — {move_count} file(s) can be moved")
            self.save_config()
        except Exception as e:
            messagebox.showerror("Preview error", str(e))

    def populate_tree(self, plans):
        self.clear_tree()
        for p in plans:
            tag = "move" if p["action"] == "Move" else "keep"
            self.tree.insert(
                "",
                "end",
                values=(
                    p["file_name"],
                    self.format_size(p["size"]),
                    p["category"],
                    p["destination"],
                    p["action"],
                ),
                tags=(tag,),
            )

    def resolve_duplicate_path(self, dest: Path, mode: str):
        if not dest.exists():
            return dest
        if mode == "skip":
            return None
        if mode == "replace":
            return dest
        stem = dest.stem
        suffix = dest.suffix
        parent = dest.parent
        index = 1
        while True:
            candidate = parent / f"{stem} ({index}){suffix}"
            if not candidate.exists():
                return candidate
            index += 1

    def write_log(self, summary: dict):
        folder = Path(self.folder_var.get())
        log_root = folder / LOG_DIR
        log_root.mkdir(exist_ok=True)
        ts = datetime.now().strftime("%Y%m%d_%H%M%S")
        log_path = log_root / f"organize_log_{ts}.json"
        with log_path.open("w", encoding="utf-8") as f:
            json.dump(summary, f, ensure_ascii=False, indent=2)
        return log_path

    def organize(self):
        if not self.last_preview:
            self.preview()
            if not self.last_preview:
                return

        root = Path(self.folder_var.get()).expanduser()
        dup_mode = self.duplicates_var.get()
        moved = []
        skipped = []
        replaced = 0
        errors = []

        for plan in self.last_preview:
            if plan["action"] == "Keep":
                continue
            src = Path(plan["source"])
            if not src.exists():
                skipped.append({"source": str(src), "reason": "missing"})
                continue

            dest = Path(plan["destination"])
            dest.parent.mkdir(parents=True, exist_ok=True)
            final_dest = self.resolve_duplicate_path(dest, dup_mode)
            if final_dest is None:
                skipped.append({"source": str(src), "reason": "duplicate-skip", "destination": str(dest)})
                continue

            try:
                original_size = src.stat().st_size
                if final_dest.exists() and dup_mode == "replace":
                    final_dest.unlink()
                    replaced += 1
                shutil.move(str(src), str(final_dest))
                moved.append({
                    "source": str(src),
                    "destination": str(final_dest),
                    "size": original_size,
                    "category": plan["category"]
                })
            except Exception as e:
                errors.append({"source": str(src), "destination": str(final_dest), "error": str(e)})

        summary = {
            "app": APP_NAME,
            "organized_at": now_str(),
            "target_folder": str(root),
            "mode": self.mode_var.get(),
            "include_subfolders": self.include_subfolders_var.get(),
            "skip_large_files": self.skip_large_var.get(),
            "large_file_limit_mb": self.large_mb_var.get(),
            "duplicate_mode": dup_mode,
            "moved_count": len(moved),
            "skipped_count": len(skipped),
            "replaced_count": replaced,
            "error_count": len(errors),
            "moved": moved,
            "skipped": skipped,
            "errors": errors,
        }
        log_path = self.write_log(summary)
        self.status_var.set(f"Completed — moved {len(moved)}, skipped {len(skipped)}, errors {len(errors)}")
        self.set_summary(
            f"Organization complete.\n\n"
            f"Moved: {len(moved)}\n"
            f"Skipped: {len(skipped)}\n"
            f"Replaced: {replaced}\n"
            f"Errors: {len(errors)}\n\n"
            f"Log saved to:\n{log_path}"
        )
        messagebox.showinfo("Completed", f"Organization complete.\nMoved: {len(moved)}\nSkipped: {len(skipped)}\nErrors: {len(errors)}")
        self.last_preview = []
        self.clear_tree()
        self.save_config()

    def open_target_folder(self):
        path = Path(self.folder_var.get())
        if path.exists() and os.name == "nt":
            os.startfile(path)

    def open_logs_folder(self):
        path = Path(self.folder_var.get()) / LOG_DIR
        path.mkdir(exist_ok=True)
        if path.exists() and os.name == "nt":
            os.startfile(path)

    def load_config(self):
        cfg_path = Path(__file__).resolve().parent.parent / CONFIG_FILE
        if not cfg_path.exists():
            return
        try:
            data = json.loads(cfg_path.read_text(encoding="utf-8"))
            self.folder_var.set(data.get("folder", self.folder_var.get()))
            self.mode_var.set(data.get("mode", self.mode_var.get()))
            self.include_subfolders_var.set(data.get("include_subfolders", False))
            self.skip_large_var.set(data.get("skip_large_files", False))
            self.large_mb_var.set(str(data.get("large_file_limit_mb", "500")))
            self.duplicates_var.set(data.get("duplicate_mode", "rename"))
        except Exception:
            pass

    def save_config(self):
        cfg_path = Path(__file__).resolve().parent.parent / CONFIG_FILE
        data = {
            "folder": self.folder_var.get(),
            "mode": self.mode_var.get(),
            "include_subfolders": self.include_subfolders_var.get(),
            "skip_large_files": self.skip_large_var.get(),
            "large_file_limit_mb": self.large_mb_var.get(),
            "duplicate_mode": self.duplicates_var.get(),
            "saved_at": now_str(),
        }
        cfg_path.write_text(json.dumps(data, ensure_ascii=False, indent=2), encoding="utf-8")


def main():
    root = tk.Tk()
    try:
        from ctypes import windll
        windll.shcore.SetProcessDpiAwareness(1)
    except Exception:
        pass
    app = DownloadOrganizerApp(root)
    root.mainloop()


if __name__ == "__main__":
    main()
