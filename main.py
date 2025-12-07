"""
Professional USB System Scanner - Enhanced GUI Application
"""

import csv
import json
import threading
from datetime import datetime
import tkinter as tk
from tkinter import ttk, messagebox, filedialog

from scanner import SystemScanner


class USBScannerGUI:
    """Main application class for the professional USB scanner GUI."""

    SCAN_INTERVAL_SECONDS = 2

    def __init__(self, root: tk.Tk) -> None:
        self.root = root
        self.root.title("Professional USB System Scanner v2.0")
        self.root.geometry("1200x800")
        self.root.resizable(True, True)

        self.scanner = SystemScanner()
        self.is_scanning = False
        self.scan_thread: threading.Thread | None = None

        # Cache TreeView references for exports and clearing
        self.treeviews: dict[str, ttk.Treeview] = {}

        # Live counters
        self.process_count_var = tk.StringVar(value="Processes: 0")
        self.connection_count_var = tk.StringVar(value="Connections: 0")

        self.setup_theme()
        self.create_widgets()
        self.update_status("Ready to scan")
        self.load_initial_data()

    # ------------------------------------------------------------------
    # UI construction helpers
    # ------------------------------------------------------------------
    def setup_theme(self) -> None:
        """Configure ttk theme and TreeView styling."""
        style = ttk.Style()
        try:
            style.theme_use("clam")
        except tk.TclError:
            pass

        style.configure("Title.TLabel", font=("Segoe UI", 16, "bold"))
        style.configure("Header.TLabel", font=("Segoe UI", 11, "bold"))
        style.configure("Accent.TButton", font=("Segoe UI", 10, "bold"))

        style.configure("Treeview", rowheight=26)
        style.configure("Treeview", font=("Segoe UI", 10), foreground="black", background="white", fieldbackground="white")
        style.configure("Treeview.Heading", font=("Segoe UI", 10, "bold"))
        style.map("Treeview", background=[("selected", "#0b5fff")], foreground=[("selected", "white")])

    def create_widgets(self) -> None:
        """Build the top banner, toolbars, status bar, and tabs."""
        title_frame = ttk.Frame(self.root)
        title_frame.pack(fill="x", padx=12, pady=(10, 4))
        ttk.Label(title_frame, text="Professional USB System Scanner", style="Title.TLabel").pack(side="left")

        toolbar = ttk.Frame(self.root)
        toolbar.pack(fill="x", padx=12, pady=4)

        self.start_button = ttk.Button(toolbar, text="▶ Start Monitoring", style="Accent.TButton", command=self.start_continuous_scan)
        self.start_button.pack(side="left", padx=4)

        self.stop_button = ttk.Button(toolbar, text="⏹ Stop Monitoring", command=self.stop_scan, state=tk.DISABLED)
        self.stop_button.pack(side="left", padx=4)

        ttk.Separator(toolbar, orient="vertical").pack(side="left", fill="y", padx=12)

        ttk.Button(toolbar, text="📄 Export CSV", command=lambda: self.export_results("csv")).pack(side="left", padx=4)
        ttk.Button(toolbar, text="🛠 Export JSON", command=lambda: self.export_results("json")).pack(side="left", padx=4)

        ttk.Separator(toolbar, orient="vertical").pack(side="left", fill="y", padx=12)

        ttk.Button(toolbar, text="🧹 Clear All", command=self.clear_all_data).pack(side="left", padx=4)

        stats_frame = ttk.Frame(self.root)
        stats_frame.pack(fill="x", padx=12, pady=(4, 0))
        ttk.Label(stats_frame, textvariable=self.process_count_var, style="Header.TLabel").pack(side="left", padx=(0, 16))
        ttk.Label(stats_frame, textvariable=self.connection_count_var, style="Header.TLabel").pack(side="left")

        status_frame = ttk.Frame(self.root)
        status_frame.pack(fill="x", padx=12, pady=(4, 8))
        ttk.Label(status_frame, text="Status:", style="Header.TLabel").pack(side="left")
        self.status_label = ttk.Label(status_frame, text="Initializing...", foreground="green")
        self.status_label.pack(side="left", padx=8)

        self.notebook = ttk.Notebook(self.root)
        self.notebook.pack(fill="both", expand=True, padx=12, pady=8)

        self.create_process_tab()
        self.create_network_tab()
        self.create_file_tab()
        self.create_services_tab()
        self.create_events_tab()

    # ------------------------------------------------------------------
    # Tab builders
    # ------------------------------------------------------------------
    def _build_tree_container(self, parent: ttk.Frame, columns: tuple[str, ...]) -> ttk.Treeview:
        container = ttk.Frame(parent)
        container.pack(fill="both", expand=True, padx=6, pady=6)

        tree = ttk.Treeview(container, columns=columns, show="headings")
        tree.grid(row=0, column=0, sticky="nsew")

        y_scroll = ttk.Scrollbar(container, orient="vertical", command=tree.yview)
        y_scroll.grid(row=0, column=1, sticky="ns")
        x_scroll = ttk.Scrollbar(container, orient="horizontal", command=tree.xview)
        x_scroll.grid(row=1, column=0, sticky="ew")

        tree.configure(yscrollcommand=y_scroll.set, xscrollcommand=x_scroll.set)

        container.grid_rowconfigure(0, weight=1)
        container.grid_columnconfigure(0, weight=1)

        return tree

    def create_process_tab(self) -> None:
        frame = ttk.Frame(self.notebook)
        self.notebook.add(frame, text="🔧 Processes")

        search_frame = ttk.Frame(frame)
        search_frame.pack(fill="x", padx=6, pady=(6, 0))
        ttk.Label(search_frame, text="Search:").pack(side="left")

        self.process_search = ttk.Entry(search_frame, width=30)
        self.process_search.pack(side="left", padx=6)
        self.process_search.bind("<KeyRelease>", lambda _e: self.filter_processes())

        columns = ("PID", "Name", "CPU %", "Memory %", "Memory (MB)", "Status")
        tree = self._build_tree_container(frame, columns)

        tree.heading("PID", text="PID")
        tree.heading("Name", text="Process Name")
        tree.heading("CPU %", text="CPU %")
        tree.heading("Memory %", text="Memory %")
        tree.heading("Memory (MB)", text="Memory (MB)")
        tree.heading("Status", text="Status")

        tree.column("PID", width=90, anchor="w")
        tree.column("Name", width=260, anchor="w")
        tree.column("CPU %", width=90, anchor="e")
        tree.column("Memory %", width=110, anchor="e")
        tree.column("Memory (MB)", width=120, anchor="e")
        tree.column("Status", width=120, anchor="center")

        self.treeviews["processes"] = tree
        self.process_tree = tree

    def create_network_tab(self) -> None:
        frame = ttk.Frame(self.notebook)
        self.notebook.add(frame, text="🌐 Network")

        search_frame = ttk.Frame(frame)
        search_frame.pack(fill="x", padx=6, pady=(6, 0))
        ttk.Label(search_frame, text="Search:").pack(side="left")

        self.network_search = ttk.Entry(search_frame, width=30)
        self.network_search.pack(side="left", padx=6)
        self.network_search.bind("<KeyRelease>", lambda _e: self.filter_network())

        columns = ("Protocol", "Local Address", "Remote Address", "State", "PID", "Process")
        tree = self._build_tree_container(frame, columns)

        for column in columns:
            tree.heading(column, text=column)
            tree.column(column, width=160, anchor="w")

        self.treeviews["network"] = tree
        self.network_tree = tree

    def create_file_tab(self) -> None:
        frame = ttk.Frame(self.notebook)
        self.notebook.add(frame, text="📁 Files")

        search_frame = ttk.Frame(frame)
        search_frame.pack(fill="x", padx=6, pady=(6, 0))
        ttk.Label(search_frame, text="Search:").pack(side="left")

        self.file_search = ttk.Entry(search_frame, width=30)
        self.file_search.pack(side="left", padx=6)
        self.file_search.bind("<KeyRelease>", lambda _e: self.filter_files())

        columns = ("Timestamp", "Action", "Name", "Path", "Size (KB)")
        tree = self._build_tree_container(frame, columns)

        for column in columns:
            tree.heading(column, text=column)

        tree.column("Timestamp", width=160, anchor="w")
        tree.column("Action", width=120, anchor="center")
        tree.column("Name", width=220, anchor="w")
        tree.column("Path", width=360, anchor="w")
        tree.column("Size (KB)", width=120, anchor="e")

        self.treeviews["files"] = tree
        self.file_tree = tree

    def create_services_tab(self) -> None:
        frame = ttk.Frame(self.notebook)
        self.notebook.add(frame, text="⚙️ Services")

        columns = ("Name", "Display Name", "Status")
        tree = self._build_tree_container(frame, columns)

        tree.heading("Name", text="Service Name")
        tree.heading("Display Name", text="Display Name")
        tree.heading("Status", text="Status")

        tree.column("Name", width=240, anchor="w")
        tree.column("Display Name", width=320, anchor="w")
        tree.column("Status", width=120, anchor="center")

        self.treeviews["services"] = tree
        self.services_tree = tree

    def create_events_tab(self) -> None:
        frame = ttk.Frame(self.notebook)
        self.notebook.add(frame, text="📝 Events")

        columns = ("Timestamp", "Level", "Source", "Details")
        tree = self._build_tree_container(frame, columns)

        for column in columns:
            tree.heading(column, text=column)
            tree.column(column, width=180, anchor="w")

        self.treeviews["events"] = tree
        self.events_tree = tree

    # ------------------------------------------------------------------
    # Status helpers
    # ------------------------------------------------------------------
    def update_status(self, message: str, color: str = "blue") -> None:
        self.status_label.config(text=message, foreground=color)
        self.root.update_idletasks()

    def update_counters(self, process_count: int, connection_count: int) -> None:
        self.process_count_var.set(f"Processes: {process_count}")
        self.connection_count_var.set(f"Connections: {connection_count}")

    # ------------------------------------------------------------------
    # Data loading
    # ------------------------------------------------------------------
    def load_initial_data(self) -> None:
        try:
            processes = self.scanner.get_running_processes()
            connections = self.scanner.get_network_connections()
            files = self.scanner.scan_recent_files()
            services = self.scanner.get_windows_services()

            self.update_process_tree(processes[:50])
            self.update_network_tree(connections[:50])
            self.update_file_tree(files[:50])
            self.update_services_tree(services[:50])
            self.update_events_tree([])

            self.update_counters(len(processes), len(connections))
        except Exception as exc:  # pragma: no cover - defensive
            self.update_status(f"Initial data load failed: {exc}", "red")

    # ------------------------------------------------------------------
    # Tree population helpers
    # ------------------------------------------------------------------
    def _safe_refresh_tree(self, tree: ttk.Treeview, rows: list[tuple], tags: list[str] | None = None) -> None:
        tree.delete(*tree.get_children())
        for row in rows:
            if tags:
                tree.insert("", "end", values=row, tags=tags)
            else:
                tree.insert("", "end", values=row)

    def update_process_tree(self, processes: list[dict]) -> None:
        rows = []
        for proc in processes:
            memory_mb = proc.get("memory", 0) / (1024 * 1024)
            memory_percent = "N/A"
            rows.append(
                (
                    proc.get("pid", "?"),
                    (proc.get("name") or "Unknown")[:60],
                    f"{proc.get('cpu', 0):.1f}",
                    memory_percent,
                    f"{memory_mb:.1f}",
                    "Running",
                )
            )
        self._safe_refresh_tree(self.process_tree, rows)

    def update_network_tree(self, connections: list[dict]) -> None:
        rows = []
        for conn in connections:
            rows.append(
                (
                    conn.get("type", "TCP"),
                    conn.get("local_address", "Unknown"),
                    conn.get("remote_address", "Unknown"),
                    conn.get("status", "N/A"),
                    conn.get("pid", "-"),
                    conn.get("process", "Unknown"),
                )
            )
        self._safe_refresh_tree(self.network_tree, rows)

    def update_file_tree(self, files: list[dict]) -> None:
        rows = []
        for file_info in files:
            size_kb = file_info.get("size", 0) / 1024
            rows.append(
                (
                    file_info.get("modified", "Unknown"),
                    "Modified",
                    file_info.get("name", "Unknown"),
                    file_info.get("path", ""),
                    f"{size_kb:.1f}",
                )
            )
        self._safe_refresh_tree(self.file_tree, rows)

    def update_services_tree(self, services: list[dict]) -> None:
        rows = []
        for svc in services:
            rows.append(
                (
                    svc.get("name", "Unknown"),
                    svc.get("display_name", svc.get("name", "")),
                    svc.get("status", "N/A"),
                )
            )
        self._safe_refresh_tree(self.services_tree, rows)

    def update_events_tree(self, events: list[dict]) -> None:
        rows = []
        for event in events:
            rows.append(
                (
                    event.get("timestamp", datetime.now().strftime("%Y-%m-%d %H:%M:%S")),
                    event.get("level", "Info"),
                    event.get("source", "System"),
                    event.get("message", "")[:120],
                )
            )
        self._safe_refresh_tree(self.events_tree, rows)

    # ------------------------------------------------------------------
    # Filtering
    # ------------------------------------------------------------------
    def filter_processes(self) -> None:
        term = self.process_search.get().lower().strip()
        for item in self.process_tree.get_children():
            values = self.process_tree.item(item, "values")
            name = values[1].lower()
            self.process_tree.item(item, open=False)
            self.process_tree.detach(item)
            if not term or term in name:
                self.process_tree.reattach(item, "", "end")

    def filter_network(self) -> None:
        term = self.network_search.get().lower().strip()
        for item in self.network_tree.get_children():
            values = self.network_tree.item(item, "values")
            text = " ".join(str(v).lower() for v in values)
            self.network_tree.detach(item)
            if not term or term in text:
                self.network_tree.reattach(item, "", "end")

    def filter_files(self) -> None:
        term = self.file_search.get().lower().strip()
        for item in self.file_tree.get_children():
            values = self.file_tree.item(item, "values")
            text = " ".join(str(v).lower() for v in values)
            self.file_tree.detach(item)
            if not term or term in text:
                self.file_tree.reattach(item, "", "end")

    # ------------------------------------------------------------------
    # Scanning lifecycle
    # ------------------------------------------------------------------
    def start_continuous_scan(self) -> None:
        if self.is_scanning:
            return

        self.is_scanning = True
        self.start_button.config(state=tk.DISABLED)
        self.stop_button.config(state=tk.NORMAL)
        self.update_status("Monitoring active...", "blue")

        self.scan_thread = threading.Thread(target=self._continuous_scan_worker, daemon=True)
        self.scan_thread.start()

    def stop_scan(self) -> None:
        if not self.is_scanning:
            return

        self.is_scanning = False
        self.start_button.config(state=tk.NORMAL)
        self.stop_button.config(state=tk.DISABLED)
        self.update_status("Monitoring paused", "orange")

    def _continuous_scan_worker(self) -> None:
        import time

        while self.is_scanning:
            try:
                processes = self.scanner.get_running_processes()
                connections = self.scanner.get_network_connections()
                files = self.scanner.scan_recent_files()
                services = self.scanner.get_windows_services()

                self.root.after(0, self.update_process_tree, processes[:100])
                self.root.after(0, self.update_network_tree, connections[:100])
                self.root.after(0, self.update_file_tree, files[:100])
                self.root.after(0, self.update_services_tree, services[:100])
                self.root.after(0, self.update_counters, len(processes), len(connections))
            except Exception as exc:  # pragma: no cover - defensive
                self.root.after(0, self.update_status, f"Scan error: {exc}", "red")

            time.sleep(self.SCAN_INTERVAL_SECONDS)

    # ------------------------------------------------------------------
    # Export & clear helpers
    # ------------------------------------------------------------------
    def clear_all_data(self) -> None:
        for tree in self.treeviews.values():
            tree.delete(*tree.get_children())
        self.update_status("All data cleared", "green")

    def export_results(self, fmt: str) -> None:
        chooser = filedialog.asksaveasfilename(
            defaultextension=f".{fmt}",
            filetypes=[(fmt.upper(), f"*.{fmt}"), ("All Files", "*.*")],
        )
        if not chooser:
            return

        try:
            if fmt == "csv":
                self._export_csv(chooser)
            else:
                self._export_json(chooser)
            self.update_status(f"Exported {fmt.upper()} successfully", "green")
        except Exception as exc:  # pragma: no cover - defensive
            messagebox.showerror("Export Error", f"Failed to export: {exc}")
            self.update_status("Export failed", "red")

    def _export_csv(self, path: str) -> None:
        with open(path, "w", newline="", encoding="utf-8") as csvfile:
            writer = csv.writer(csvfile)
            writer.writerow(["Professional USB System Scanner Export"])
            writer.writerow(["Generated", datetime.now().strftime("%Y-%m-%d %H:%M:%S")])
            writer.writerow([])

            for tab_name, tree in self.treeviews.items():
                writer.writerow([tab_name.upper()])
                writer.writerow([tree.heading(col)["text"] for col in tree["columns"]])
                for item in tree.get_children():
                    writer.writerow(tree.item(item, "values"))
                writer.writerow([])

    def _export_json(self, path: str) -> None:
        data: dict[str, list[dict[str, str]]] = {}
        for tab_name, tree in self.treeviews.items():
            headers = [tree.heading(col)["text"] for col in tree["columns"]]
            rows: list[dict[str, str]] = []
            for item in tree.get_children():
                values = tree.item(item, "values")
                rows.append(dict(zip(headers, values)))
            data[tab_name] = rows

        payload = {
            "exported_at": datetime.now().isoformat(timespec="seconds"),
            "tabs": data,
        }

        with open(path, "w", encoding="utf-8") as jsonfile:
            json.dump(payload, jsonfile, indent=2)


def main() -> None:
    root = tk.Tk()
    app = USBScannerGUI(root)
    root.mainloop()


if __name__ == "__main__":
    main()