"""envoy - a read-only viewer for environment variables, with PATH-style splitting."""
import json
import os
import re
import tkinter as tk
from tkinter import ttk, filedialog, messagebox

PATH_NAMES = {"PATH", "PYTHONPATH", "MANPATH", "CLASSPATH", "LD_LIBRARY_PATH", "LIBRARY_PATH",
              "CPATH", "DYLD_LIBRARY_PATH", "PATHEXT", "NODE_PATH", "GOPATH", "INFOPATH", "XDG_DATA_DIRS",
              "XDG_CONFIG_DIRS"}


def config_dir(name="envoy"):
    base = os.environ.get("APPDATA") if os.name == "nt" else os.path.expanduser("~/.config")
    path = os.path.join(base or os.path.expanduser("~"), name)
    os.makedirs(path, exist_ok=True)
    return path


def is_pathlike(name, value):
    """True for well-known list variables, or any value holding several separators."""
    return name.upper() in PATH_NAMES or (os.pathsep in value and value.count(os.pathsep) >= 1
                                          and os.sep in value)


def split_entries(value):
    return [part for part in value.split(os.pathsep) if part != ""]


def entry_status(entry):
    expanded = os.path.expandvars(os.path.expanduser(entry))
    if os.path.isdir(expanded):
        return "directory"
    if os.path.exists(expanded):
        return "file"
    return "missing"


def filter_items(items, needle):
    needle = needle.lower().strip()
    return [(k, v) for k, v in items if needle in k.lower() or needle in v.lower()]


def to_dotenv(items):
    lines = []
    for name, value in items:
        if re.fullmatch(r"[A-Za-z0-9_./:@%+=,-]*", value):
            lines.append("%s=%s" % (name, value))
        else:
            esc = value.replace("\\", "\\\\").replace('"', '\\"').replace("\n", "\\n")
            lines.append('%s="%s"' % (name, esc))
    return "\n".join(lines) + "\n"


def to_json(items):
    return json.dumps(dict(items), indent=2, sort_keys=True) + "\n"


class Envoy:
    def __init__(self, root):
        self.root = root
        root.title("envoy")
        root.geometry("900x620")
        self.search = tk.StringVar()
        self.status = tk.StringVar()
        top = ttk.Frame(root, padding=6)
        top.pack(fill="x")
        ttk.Label(top, text="Search").pack(side="left")
        entry = ttk.Entry(top, textvariable=self.search)
        entry.pack(side="left", fill="x", expand=True, padx=4)
        entry.focus_set()
        ttk.Button(top, text="Reload", command=self.reload).pack(side="left")
        ttk.Button(top, text="Copy value", command=self.copy_value).pack(side="left", padx=4)
        ttk.Button(top, text="Export .env...", command=lambda: self.export("env")).pack(side="left")
        ttk.Button(top, text="Export JSON...", command=lambda: self.export("json")).pack(side="left", padx=4)
        panes = ttk.PanedWindow(root, orient="vertical")
        panes.pack(fill="both", expand=True, padx=6)
        self.tree = self.make_tree(panes, ("name", "value"), ("Name", "Value"), (220, 600))
        self.parts = self.make_tree(panes, ("entry", "state"), ("List entry", "Exists?"), (600, 120))
        self.parts.tag_configure("missing", foreground="#b00020")
        ttk.Label(root, textvariable=self.status, padding=6).pack(fill="x")
        self.search.trace_add("write", lambda *a: self.reload(keep=True))
        self.tree.bind("<<TreeviewSelect>>", lambda e: self.show_parts())
        root.bind("<Control-f>", lambda e: entry.focus_set())
        root.bind("<Control-c>", self.copy_event)
        root.bind("<F5>", lambda e: self.reload())
        self.reload()

    def make_tree(self, panes, cols, heads, widths):
        frame = ttk.Frame(panes)
        tree = ttk.Treeview(frame, columns=cols, show="headings", height=10)
        for col, head, width in zip(cols, heads, widths):
            tree.heading(col, text=head)
            tree.column(col, width=width, anchor="w")
        bar = ttk.Scrollbar(frame, command=tree.yview)
        tree.config(yscrollcommand=bar.set)
        tree.pack(side="left", fill="both", expand=True)
        bar.pack(side="right", fill="y")
        panes.add(frame, weight=1)
        return tree

    def items(self):
        return sorted(os.environ.items(), key=lambda kv: kv[0].lower())

    def visible(self):
        return filter_items(self.items(), self.search.get())

    def reload(self, keep=False):
        shown = self.visible()
        self.tree.delete(*self.tree.get_children())
        for name, value in shown:
            self.tree.insert("", "end", iid=name, values=(name, value.replace("\n", "\\n")))
        self.parts.delete(*self.parts.get_children())
        self.status.set("%d of %d variables (read-only)" % (len(shown), len(os.environ)))

    def selected(self):
        sel = self.tree.selection()
        return (sel[0], os.environ.get(sel[0], "")) if sel else None

    def show_parts(self):
        self.parts.delete(*self.parts.get_children())
        chosen = self.selected()
        if not chosen or not is_pathlike(*chosen):
            return
        missing = 0
        for part in split_entries(chosen[1]):
            state = entry_status(part)
            missing += state == "missing"
            self.parts.insert("", "end", values=(part, state), tags=(state,))
        self.status.set("%s: %d entries, %d missing" % (chosen[0], len(self.parts.get_children()), missing))

    def copy_text(self, text):
        self.root.clipboard_clear()
        self.root.clipboard_append(text)

    def copy_value(self):
        chosen = self.selected()
        if chosen:
            self.copy_text(chosen[1])
            self.status.set("Copied the value of %s" % chosen[0])

    def copy_event(self, event):
        if not isinstance(event.widget, ttk.Entry):
            self.copy_value()

    def export(self, kind):
        ext = ".env" if kind == "env" else ".json"
        name = filedialog.asksaveasfilename(defaultextension=ext, initialfile="environment" + ext)
        if not name:
            return
        data = to_dotenv(self.visible()) if kind == "env" else to_json(self.visible())
        try:
            with open(name, "w", encoding="utf-8") as fh:
                fh.write(data)
        except OSError as err:
            messagebox.showerror("envoy", str(err))
            return
        self.status.set("Wrote %s (secrets included; keep it private)" % os.path.basename(name))


def main():
    root = tk.Tk()
    Envoy(root)
    root.mainloop()


if __name__ == "__main__":
    main()
