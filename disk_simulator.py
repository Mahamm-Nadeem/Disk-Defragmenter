import tkinter as tk
from tkinter import ttk, messagebox
import random
import copy

class DiskSimulatorEngine:
    def __init__(self, total_capacity=100):
        self.total_capacity = total_capacity
        self.disk = [None] * total_capacity
        self.files = {}

    def configure_disk(self, total_capacity):
        self.total_capacity = total_capacity
        self.disk = [None] * total_capacity
        self.files.clear()

    def add_file(self, file_id, num_blocks, color):
        free_indices = [i for i, block in enumerate(self.disk) if block is None]
        if len(free_indices) < num_blocks:
            return False
        chosen_indices = random.sample(free_indices, num_blocks)
        for idx in chosen_indices:
            self.disk[idx] = file_id
        self.files[file_id] = {"color": color, "blocks": sorted(chosen_indices)}
        return True

    def delete_file(self, file_id):
        if file_id not in self.files:
            return False
        for idx in self.files[file_id]["blocks"]:
            self.disk[idx] = None
        del self.files[file_id]
        return True

    def calculate_fragmentation_ratio(self):
        if not self.files:
            return 0.0
        fragmented = sum(
            1 for fid, meta in self.files.items()
            if any(meta["blocks"][i+1] != meta["blocks"][i] + 1
                   for i in range(len(meta["blocks"]) - 1))
        )
        return (fragmented / len(self.files)) * 100

    def get_fragmented_files(self):
        return [
            fid for fid, meta in self.files.items()
            if any(meta["blocks"][i+1] != meta["blocks"][i] + 1
                   for i in range(len(meta["blocks"]) - 1))
        ]

    def calculate_contiguity_score(self):
        if not self.files:
            return 100.0
        total_frags = sum(
            1 + sum(1 for i in range(len(meta["blocks"]) - 1)
                    if meta["blocks"][i+1] != meta["blocks"][i] + 1)
            for meta in self.files.values()
        )
        return max(0, 100 - (total_frags - len(self.files)) * 5)

    def calculate_free_space_clusters(self):
        clusters = []
        current = 0
        for b in self.disk:
            if b is None:
                current += 1
            elif current > 0:
                clusters.append(current)
                current = 0
        if current > 0:
            clusters.append(current)
        avg = sum(clusters) // len(clusters) if clusters else 0
        return len(clusters), avg

    def calculate_simulated_seek_time(self):
        seek = 0
        for meta in self.files.values():
            b = meta["blocks"]
            for i in range(len(b) - 1):
                seek += abs(b[i+1] - b[i])
        return seek

    def get_disk_usage_percentage(self):
        return (sum(1 for b in self.disk if b is not None) / self.total_capacity) * 100

    def get_largest_file(self):
        if not self.files:
            return "None", 0
        largest = max(self.files.items(), key=lambda item: len(item[1]["blocks"]))
        return largest[0], len(largest[1]["blocks"])

BG         = "#0D1117"
SURFACE    = "#161B22"
SURFACE2   = "#21262D"
BORDER     = "#30363D"
ACCENT     = "#58A6FF"
ACCENT2    = "#3FB950"
DANGER     = "#F85149"
WARNING    = "#D29922"
TEXT       = "#E6EDF3"
TEXT_DIM   = "#8B949E"
TEXT_TITLE = "#FFFFFF"

FILE_COLORS = [
    "#58A6FF", "#3FB950", "#F78166", "#D2A8FF",
    "#FFA657", "#39D353", "#FF7B72", "#79C0FF",
]

def draw_disk_on_canvas(canvas, disk, files, used_colors, capacity):
    canvas.delete("all")
    w = canvas.winfo_width()
    h = canvas.winfo_height()
    if w < 10 or h < 10:
        return
    cols = 20 if capacity > 50 else 10
    rows = (capacity + cols - 1) // cols
    margin = 2
    bs = min((w - 20) // cols, (h - 20) // rows, 28)
    for i in range(capacity):
        r, c = i // cols, i % cols
        x = 10 + c * (bs + margin)
        y = 10 + r * (bs + margin)
        fid = disk[i]
        if fid:
            col = used_colors.get(fid, "#444")
            canvas.create_rectangle(x, y, x+bs, y+bs, fill=col, outline="#0D1117", width=1)
            canvas.create_text(x+bs//2, y+bs//2, text=str(fid)[:3],
                               fill="white", font=("Consolas", 6, "bold"))
        else:
            canvas.create_rectangle(x, y, x+bs, y+bs,
                                    fill=SURFACE2, outline=BORDER, width=1)

class BeforeAfterWindow:
    def __init__(self, parent, before_disk, after_disk, files_snap,
                 used_colors, capacity, before_frag, after_frag,
                 before_seek, after_seek):
        win = tk.Toplevel(parent)
        win.title("Before vs After — Defragmentation Report")
        win.configure(bg=BG)
        win.geometry("900x560")
        win.grab_set()

        tk.Label(win, text="DEFRAGMENTATION REPORT",
                 font=("Consolas", 14, "bold"), fg=ACCENT, bg=BG).pack(pady=(18, 4))

        stat_row = tk.Frame(win, bg=BG)
        stat_row.pack(fill=tk.X, padx=30, pady=8)

        def stat_card(parent, label, before_val, after_val, good_low=True):
            f = tk.Frame(parent, bg=SURFACE, bd=0, highlightthickness=1,
                         highlightbackground=BORDER)
            f.pack(side=tk.LEFT, expand=True, fill=tk.X, padx=6)
            tk.Label(f, text=label, font=("Consolas", 8), fg=TEXT_DIM, bg=SURFACE).pack(pady=(8,2))
            arrow = "↓" if good_low else "↑"
            col = ACCENT2
            tk.Label(f, text=f"{before_val}  {arrow}  {after_val}",
                     font=("Consolas", 11, "bold"), fg=col, bg=SURFACE).pack(pady=(0,8))

        stat_card(stat_row, "FRAGMENTATION %",
                  f"{before_frag:.1f}%", f"{after_frag:.1f}%", good_low=True)
        stat_card(stat_row, "SEEK TIME (steps)",
                  f"{before_seek}", f"{after_seek}", good_low=True)

        canvases_row = tk.Frame(win, bg=BG)
        canvases_row.pack(fill=tk.BOTH, expand=True, padx=20, pady=10)

        for col_idx, (title, disk_snap) in enumerate([
            ("BEFORE — Fragmented", before_disk),
            ("AFTER — Organized",   after_disk),
        ]):
            col_frame = tk.Frame(canvases_row, bg=BG)
            col_frame.pack(side=tk.LEFT, expand=True, fill=tk.BOTH, padx=10)
            accent_col = DANGER if col_idx == 0 else ACCENT2
            tk.Label(col_frame, text=title, font=("Consolas", 10, "bold"),
                     fg=accent_col, bg=BG).pack(pady=(0,6))
            c = tk.Canvas(col_frame, bg=SURFACE, bd=0,
                          highlightthickness=1, highlightbackground=BORDER)
            c.pack(fill=tk.BOTH, expand=True)
            c.update()
            draw_disk_on_canvas(c, disk_snap, files_snap, used_colors, capacity)
            c.bind("<Configure>",
                   lambda e, cv=c, d=disk_snap: draw_disk_on_canvas(
                       cv, d, files_snap, used_colors, capacity))

        tk.Button(win, text="Close", command=win.destroy,
                  bg=SURFACE2, fg=TEXT, font=("Consolas", 9),
                  relief=tk.FLAT, padx=20, pady=6,
                  activebackground=BORDER, activeforeground=TEXT_TITLE).pack(pady=12)

class DiskSimulatorUI:
    def __init__(self, root):
        self.root = root
        self.root.title("Visual Disk Defragmenter — Group P")
        self.root.geometry("1200x740")
        self.root.configure(bg=BG)
        self.root.minsize(900, 600)

        self.engine     = DiskSimulatorEngine(100)
        self.used_colors = {}
        self._color_idx  = 0
        self._anim_steps = []
        self._anim_id    = None

        self._build_ui()
        self._refresh_canvas_grid()
        self.update_dashboard()

    def _next_color(self):
        col = FILE_COLORS[self._color_idx % len(FILE_COLORS)]
        self._color_idx += 1
        return col

    def _label(self, parent, text, font_size=9, bold=False, fg=TEXT_DIM, bg=None):
        bg = bg or BG
        weight = "bold" if bold else "normal"
        return tk.Label(parent, text=text,
                        font=("Consolas", font_size, weight),
                        fg=fg, bg=bg)

    def _btn(self, parent, text, cmd, color=ACCENT, text_color=BG, **kw):
        return tk.Button(
            parent, text=text, command=cmd,
            bg=color, fg=text_color,
            font=("Consolas", 9, "bold"),
            relief=tk.FLAT, bd=0,
            activebackground=BORDER, activeforeground=TEXT_TITLE,
            cursor="hand2", padx=12, pady=7,
            **kw
        )

    def _entry(self, parent, default=""):
        e = tk.Entry(parent,
                     bg=SURFACE2, fg=TEXT,
                     insertbackground=TEXT,
                     font=("Consolas", 10),
                     relief=tk.FLAT,
                     bd=0,
                     highlightthickness=1,
                     highlightbackground=BORDER,
                     highlightcolor=ACCENT)
        e.insert(0, default)
        return e

    def _section_label(self, parent, text):
        f = tk.Frame(parent, bg=BG)
        f.pack(fill=tk.X, padx=14, pady=(14, 4))
        tk.Label(f, text="▸ " + text,
                 font=("Consolas", 8, "bold"),
                 fg=ACCENT, bg=BG).pack(side=tk.LEFT)
        tk.Frame(f, bg=BORDER, height=1).pack(side=tk.LEFT, fill=tk.X, expand=True, padx=(6,0))

    def _build_ui(self):
        banner = tk.Frame(self.root, bg=SURFACE, height=52)
        banner.pack(fill=tk.X, side=tk.TOP)
        banner.pack_propagate(False)
        left_accent = tk.Frame(banner, bg=ACCENT, width=4)
        left_accent.pack(side=tk.LEFT, fill=tk.Y)
        tk.Label(banner, text="  VISUAL DISK DEFRAGMENTER",
                 font=("Consolas", 14, "bold"),
                 fg=TEXT_TITLE, bg=SURFACE).pack(side=tk.LEFT, pady=12)
        tk.Label(banner, text="  //  Group P  //  Storage Simulation",
                 font=("Consolas", 9),
                 fg=TEXT_DIM, bg=SURFACE).pack(side=tk.LEFT, pady=12)

        body = tk.Frame(self.root, bg=BG)
        body.pack(fill=tk.BOTH, expand=True)

        self.sidebar = tk.Frame(body, bg=BG, width=260)
        self.sidebar.pack(side=tk.LEFT, fill=tk.Y, padx=(10,0), pady=10)
        self.sidebar.pack_propagate(False)

        self.main_area = tk.Frame(body, bg=BG)
        self.main_area.pack(side=tk.LEFT, fill=tk.BOTH, expand=True, padx=10, pady=10)

        self._build_sidebar()
        self._build_main_area()

    def _build_sidebar(self):
        s = self.sidebar

        self._section_label(s, "DISK SETUP")
        self._label(s, "Capacity (blocks)", bg=BG).pack(anchor=tk.W, padx=14)
        self.ent_cap = self._entry(s, "100")
        self.ent_cap.pack(fill=tk.X, padx=14, pady=(3,6))
        self._btn(s, "⟳  Initialize Disk", self.handle_init,
                  color=SURFACE2, text_color=TEXT).pack(fill=tk.X, padx=14, pady=2)

        self._section_label(s, "FILE MANAGER")
        self._label(s, "File Name", bg=BG).pack(anchor=tk.W, padx=14)
        self.ent_name = self._entry(s, "File_A")
        self.ent_name.pack(fill=tk.X, padx=14, pady=(3,6))
        self._label(s, "Size (blocks)", bg=BG).pack(anchor=tk.W, padx=14)
        self.ent_size = self._entry(s, "8")
        self.ent_size.pack(fill=tk.X, padx=14, pady=(3,6))
        self._btn(s, "+  Allocate File", self.handle_add,
                  color=ACCENT, text_color=BG).pack(fill=tk.X, padx=14, pady=2)

        self._section_label(s, "DELETE FILE")
        self.cmb_del = ttk.Combobox(s, state="readonly", font=("Consolas", 9))
        style = ttk.Style()
        style.theme_use("clam")
        style.configure("TCombobox",
                        fieldbackground=SURFACE2, background=SURFACE2,
                        foreground=TEXT, selectbackground=SURFACE2,
                        selectforeground=TEXT, bordercolor=BORDER,
                        arrowcolor=TEXT_DIM)
        self.cmb_del.pack(fill=tk.X, padx=14, pady=(3,6))
        self._btn(s, "✕  Purge File", self.handle_del,
                  color=DANGER, text_color="white").pack(fill=tk.X, padx=14, pady=2)

        tk.Frame(s, bg=BORDER, height=1).pack(fill=tk.X, padx=14, pady=14)
        self.btn_defrag_ref = tk.Button(
            s, text="⚡  START DEFRAGMENTATION",
            command=self.trigger_compaction,
            bg=ACCENT2, fg=BG,
            font=("Consolas", 10, "bold"),
            relief=tk.FLAT, bd=0,
            activebackground="#2ea043",
            activeforeground=BG,
            cursor="hand2", padx=10, pady=12
        )
        self.btn_defrag_ref.pack(fill=tk.X, padx=14)

        self._section_label(s, "FRAGMENTED FILES")
        list_frame = tk.Frame(s, bg=SURFACE, bd=0,
                              highlightthickness=1, highlightbackground=BORDER)
        list_frame.pack(fill=tk.BOTH, expand=True, padx=14, pady=(4,10))
        self.frag_listbox = tk.Listbox(
            list_frame, bg=SURFACE, fg=WARNING,
            font=("Consolas", 9), relief=tk.FLAT, bd=0,
            selectbackground=SURFACE2, highlightthickness=0,
            activestyle="none"
        )
        self.frag_listbox.pack(fill=tk.BOTH, expand=True, padx=4, pady=4)

    def _build_main_area(self):
        m = self.main_area

        dash = tk.Frame(m, bg=BG)
        dash.pack(fill=tk.X, pady=(0, 10))
        self.stats = {}
        items = [
            ("Fragmentation",  "0.0%",   DANGER),
            ("Contiguity",     "100%",   ACCENT2),
            ("Disk Usage",     "0.0%",   ACCENT),
            ("Largest File",   "None",   "#D2A8FF"),
            ("Seek Time",      "0 steps",WARNING),
            ("Free Clusters",  "—",      TEXT_DIM),
        ]
        for i, (title, default, accent_col) in enumerate(items):
            card = tk.Frame(dash, bg=SURFACE, bd=0,
                            highlightthickness=1, highlightbackground=BORDER,
                            padx=12, pady=10)
            card.grid(row=0, column=i, sticky="nsew", padx=4)
            dash.grid_columnconfigure(i, weight=1)
            tk.Frame(card, bg=accent_col, height=3).pack(fill=tk.X, pady=(0,6))
            tk.Label(card, text=title.upper(),
                     font=("Consolas", 7, "bold"),
                     fg=TEXT_DIM, bg=SURFACE).pack(anchor=tk.W)
            val_lbl = tk.Label(card, text=default,
                               font=("Consolas", 12, "bold"),
                               fg=TEXT_TITLE, bg=SURFACE)
            val_lbl.pack(anchor=tk.W, pady=(2, 0))
            self.stats[title] = val_lbl

        canvas_label_row = tk.Frame(m, bg=BG)
        canvas_label_row.pack(fill=tk.X, pady=(0,4))
        tk.Label(canvas_label_row, text="DISK BLOCK MAP",
                 font=("Consolas", 9, "bold"),
                 fg=ACCENT, bg=BG).pack(side=tk.LEFT)
        self.status_lbl = tk.Label(canvas_label_row, text="Ready",
                                   font=("Consolas", 8),
                                   fg=ACCENT2, bg=BG)
        self.status_lbl.pack(side=tk.RIGHT)

        self.canvas = tk.Canvas(m, bg=SURFACE, bd=0,
                                highlightthickness=1,
                                highlightbackground=BORDER)
        self.canvas.pack(fill=tk.BOTH, expand=True)
        self.canvas.bind("<Configure>", lambda e: self._refresh_canvas_grid())

        self.legend_frame = tk.Frame(m, bg=BG)
        self.legend_frame.pack(fill=tk.X, pady=(6, 0))
        tk.Label(self.legend_frame, text="Legend: ",
                 font=("Consolas", 8), fg=TEXT_DIM, bg=BG).pack(side=tk.LEFT)
        tk.Frame(self.legend_frame, bg=SURFACE2, width=12, height=12,
                 highlightthickness=1, highlightbackground=BORDER).pack(side=tk.LEFT, padx=(0,2))
        tk.Label(self.legend_frame, text="Free  ",
                 font=("Consolas", 8), fg=TEXT_DIM, bg=BG).pack(side=tk.LEFT)
        self.legend_items = {}

    def _refresh_canvas_grid(self):
        self.canvas.delete("all")
        w = self.canvas.winfo_width()
        h = self.canvas.winfo_height()
        if w < 10 or h < 10:
            return
        cap  = self.engine.total_capacity
        cols = 20 if cap > 50 else 10
        margin = 2
        bs = min((w - 24) // cols, (h - 24) // ((cap + cols - 1) // cols), 30)
        for i in range(cap):
            r, c = i // cols, i % cols
            x = 12 + c * (bs + margin)
            y = 12 + r * (bs + margin)
            fid = self.engine.disk[i]
            if fid:
                col = self.used_colors.get(fid, "#555")
                self.canvas.create_rectangle(x, y, x+bs, y+bs,
                                             fill=col, outline=BG, width=1)
                self.canvas.create_text(x+bs//2, y+bs//2,
                                        text=str(fid)[:3],
                                        fill="white",
                                        font=("Consolas", 6, "bold"))
            else:
                self.canvas.create_rectangle(x, y, x+bs, y+bs,
                                             fill=SURFACE2,
                                             outline=BORDER, width=1)

    def _update_legend(self):
        for w in list(self.legend_items.values()):
            w.destroy()
        self.legend_items.clear()
        for fid, col in self.used_colors.items():
            swatch = tk.Frame(self.legend_frame, bg=col, width=12, height=12)
            swatch.pack(side=tk.LEFT, padx=(4,2))
            lbl = tk.Label(self.legend_frame, text=fid + "  ",
                           font=("Consolas", 8), fg=TEXT_DIM, bg=BG)
            lbl.pack(side=tk.LEFT)
            self.legend_items[fid + "_s"] = swatch
            self.legend_items[fid + "_l"] = lbl

    def update_dashboard(self):
        frag = self.engine.calculate_fragmentation_ratio()
        self.stats["Fragmentation"].config(text=f"{frag:.1f}%",
            fg=DANGER if frag > 30 else (WARNING if frag > 0 else ACCENT2))
        self.stats["Contiguity"].config(
            text=f"{self.engine.calculate_contiguity_score():.1f}%")
        self.stats["Disk Usage"].config(
            text=f"{self.engine.get_disk_usage_percentage():.1f}%")
        name, sz = self.engine.get_largest_file()
        self.stats["Largest File"].config(text=f"{name} ({sz}b)")
        self.stats["Seek Time"].config(
            text=f"{self.engine.calculate_simulated_seek_time()} steps")
        c_cnt, c_avg = self.engine.calculate_free_space_clusters()
        self.stats["Free Clusters"].config(text=f"{c_cnt} grp / avg {c_avg}")
        self.cmb_del['values'] = list(self.engine.files.keys())
        self.frag_listbox.delete(0, tk.END)
        ff = self.engine.get_fragmented_files()
        if ff:
            for f in ff:
                self.frag_listbox.insert(tk.END, f"  ⚠ {f}")
        else:
            self.frag_listbox.insert(tk.END, "  ✔ No fragmented files")
            self.frag_listbox.itemconfig(0, fg=ACCENT2)
        self._update_legend()

    def handle_init(self):
        if self.engine.files and not messagebox.askyesno(
                "Confirm", "This will clear all files. Continue?"):
            return
        try:
            cap = int(self.ent_cap.get())
            self.engine.configure_disk(cap)
            self.used_colors.clear()
            self._color_idx = 0
            self._refresh_canvas_grid()
            self.update_dashboard()
            self.status_lbl.config(text=f"Disk initialized — {cap} blocks", fg=ACCENT2)
        except ValueError:
            messagebox.showerror("Error", "Enter a valid number")

    def handle_add(self):
        fid = self.ent_name.get().strip()
        if not fid:
            return
        try:
            sz = int(self.ent_size.get())
        except ValueError:
            messagebox.showerror("Error", "Enter valid block size")
            return
        if fid in self.engine.files:
            messagebox.showwarning("Duplicate", f"File '{fid}' already exists")
            return
        col = self._next_color()
        if self.engine.add_file(fid, sz, col):
            self.used_colors[fid] = col
            self._refresh_canvas_grid()
            self.update_dashboard()
            self.status_lbl.config(text=f"Allocated '{fid}' ({sz} blocks)", fg=ACCENT2)
        else:
            messagebox.showerror("Error", "Not enough free space on disk")

    def handle_del(self):
        target = self.cmb_del.get()
        if not target:
            return
        if self.engine.delete_file(target):
            if target in self.used_colors:
                del self.used_colors[target]
            self._refresh_canvas_grid()
            self.update_dashboard()
            self.status_lbl.config(text=f"Deleted '{target}'", fg=DANGER)

    def trigger_compaction(self):
        if not self.engine.files:
            messagebox.showinfo("Info", "No files on disk.")
            return

        before_disk  = list(self.engine.disk)
        before_files = copy.deepcopy(self.engine.files)
        before_frag  = self.engine.calculate_fragmentation_ratio()
        before_seek  = self.engine.calculate_simulated_seek_time()

        all_files    = list(self.engine.files.keys())
        temp_disk    = [None] * self.engine.total_capacity
        temp_files   = copy.deepcopy(self.engine.files)
        cursor       = 0
        steps        = []

        for fid in all_files:
            cnt = len(temp_files[fid]["blocks"])
            new_blocks = list(range(cursor, cursor + cnt))
            for b_i, new_b in enumerate(new_blocks):
                snap    = list(temp_disk)
                snap[new_b] = fid
                steps.append((snap, f"Moving {fid} → block {new_b}"))
                temp_disk[new_b] = fid
            temp_files[fid]["blocks"] = new_blocks
            cursor += cnt

        steps.append((list(temp_disk), "Defragmentation complete ✔"))

        after_disk  = list(temp_disk)
        after_files = temp_files

        self._anim_steps = steps
        self._anim_after_disk  = after_disk
        self._anim_after_files = after_files
        self._anim_before_disk  = before_disk
        self._anim_before_files = before_files
        self._anim_before_frag  = before_frag
        self._anim_before_seek  = before_seek
        self._anim_idx    = 0

        self.btn_defrag_ref.config(state=tk.DISABLED)
        self.status_lbl.config(text="Animating…", fg=WARNING)
        self._run_anim_frame()

    def _run_anim_frame(self):
        if self._anim_idx >= len(self._anim_steps):
            self.engine.disk  = self._anim_after_disk
            self.engine.files = self._anim_after_files
            self._refresh_canvas_grid()
            self.update_dashboard()
            self.btn_defrag_ref.config(state=tk.NORMAL)
            after_frag = self.engine.calculate_fragmentation_ratio()
            after_seek = self.engine.calculate_simulated_seek_time()
            BeforeAfterWindow(
                self.root,
                self._anim_before_disk,
                self._anim_after_disk,
                self._anim_before_files,
                self.used_colors,
                self.engine.total_capacity,
                self._anim_before_frag,
                after_frag,
                self._anim_before_seek,
                after_seek,
            )
            return

        snap, msg = self._anim_steps[self._anim_idx]
        self._anim_idx += 1

        self._draw_snapshot(snap)
        self.status_lbl.config(text=msg, fg=WARNING)
        delay = max(18, 350 // max(len(self._anim_steps), 1))
        self._anim_id = self.root.after(delay, self._run_anim_frame)

    def _draw_snapshot(self, disk_snap):
        self.canvas.delete("all")
        w = self.canvas.winfo_width()
        h = self.canvas.winfo_height()
        if w < 10 or h < 10:
            return
        cap  = self.engine.total_capacity
        cols = 20 if cap > 50 else 10
        margin = 2
        bs = min((w - 24) // cols, (h - 24) // ((cap + cols - 1) // cols), 30)
        for i in range(cap):
            r, c = i // cols, i % cols
            x = 12 + c * (bs + margin)
            y = 12 + r * (bs + margin)
            fid = disk_snap[i]
            if fid:
                col = self.used_colors.get(fid, "#555")
                self.canvas.create_rectangle(x, y, x+bs, y+bs,
                                             fill=col, outline=BG, width=1)
                self.canvas.create_text(x+bs//2, y+bs//2,
                                        text=str(fid)[:3],
                                        fill="white",
                                        font=("Consolas", 6, "bold"))
            else:
                self.canvas.create_rectangle(x, y, x+bs, y+bs,
                                             fill=SURFACE2, outline=BORDER, width=1)

if __name__ == "__main__":
    root = tk.Tk()
    app  = DiskSimulatorUI(root)
    root.mainloop()