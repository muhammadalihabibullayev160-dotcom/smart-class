"""Native Windows classroom messaging interface."""
import json
import threading
import time
import tkinter as tk
from tkinter import ttk, filedialog, simpledialog, messagebox
from pathlib import Path
from urllib.request import build_opener, HTTPCookieProcessor, Request
from urllib.parse import urlsplit
from http.cookiejar import CookieJar

BG = "#070b16"
PANEL = "#111a2d"
INK = "#e9f4ff"
BLUE = "#00d8ff"
VIOLET = "#a78bfa"
MUTED = "#91a6c4"
BORDER = "#263654"
GREEN = "#46f2b0"
AMBER = "#ffc66d"


class NeonPanel(tk.Frame):
    """A layered accent border with clipped circuit details."""
    def __init__(self, parent, accent=BLUE, padding=12):
        super().__init__(parent, bg=BG)
        self.surface = tk.Canvas(self, bg=BG, highlightthickness=0)
        self.surface.place(relwidth=1, relheight=1)
        self.content = tk.Frame(self, bg=PANEL)
        self.content.pack(fill="both", expand=True, padx=padding, pady=padding)
        self.accent = accent
        self.bind("<Configure>", self.paint)

    def paint(self, event):
        c = self.surface
        c.delete("all")
        w, h = event.width, event.height
        if w < 30 or h < 30:
            return
        for inset, color, width in ((2, "#172741", 5), (5, "#23365b", 3), (7, self.accent, 1)):
            a = inset
            points = (a+10,a,w-a-10,a,w-a,a+10,w-a,h-a-10,w-a-10,h-a,a+10,h-a,a,h-a-10,a,a+10,a+10,a)
            c.create_line(*points, fill=color, width=width)
        c.create_line(12,7, min(w//3,100),7, fill=self.accent, width=3)
        c.create_line(w-12,h-7,max(w*2//3,w-100),h-7,fill=self.accent,width=3)


class NeonTile(tk.Canvas):
    def __init__(self, parent, label, command, accent, icon):
        super().__init__(parent, bg=BG, highlightthickness=0, width=125, height=94,
                         cursor="hand2", takefocus=True)
        self.label, self.command, self.accent, self.icon = label, command, accent, icon
        self.hover = False
        self.bind("<Configure>", self.draw)
        self.bind("<Enter>", lambda event: self.set_hover(True))
        self.bind("<Leave>", lambda event: self.set_hover(False))
        self.bind("<Button-1>", lambda event: self.command())
        self.bind("<Return>", lambda event: self.command())
        self.bind("<space>", lambda event: self.command())
        self.bind("<FocusIn>", lambda event: self.draw())
        self.bind("<FocusOut>", lambda event: self.draw())

    def set_hover(self, value):
        self.hover = value
        self.draw()

    def draw(self, event=None):
        self.delete("all")
        w, h = self.winfo_width(), self.winfo_height()
        if w < 24 or h < 24:
            return
        fill = "#243850" if self.hover else "#151d32"
        self.create_rectangle(3,3,w-3,h-3,fill=fill,outline="#24354e",width=5)
        self.create_rectangle(6,6,w-6,h-6,outline=self.accent,width=2 if self.hover or self.focus_get()==self else 1)
        self.create_line(8,8,32,8,fill=self.accent,width=3)
        self.create_line(w-32,h-8,w-8,h-8,fill=self.accent,width=3)
        self.create_text(w/2,h*.34,text=self.icon,fill=self.accent,font=("Segoe UI",21,"bold"))
        self.create_text(w/2,h*.72,text=self.label,fill=INK,width=max(20,w-18),font=("Segoe UI",10,"bold"))


class Client:
    def __init__(self, address):
        self.address = address.rstrip("/")
        self.opener = build_opener(HTTPCookieProcessor(CookieJar()))

    def request(self, path, data=None):
        body = None if data is None else json.dumps(data).encode()
        req = Request(self.address + path, data=body,
                      headers={"Content-Type": "application/json"})
        with self.opener.open(req, timeout=2) as response:
            return json.load(response)


class Desktop:
    def __init__(self, role, server_args=None):
        self.role = role
        self.server_args = server_args or []
        self.server = None
        self.client = None
        self.root = tk.Tk()
        self.root.title("SmartClass Pro — " + ("Admin" if role == "admin" else "User"))
        self.root.geometry("1400x850")
        self.root.option_add("*Font", ("Segoe UI", 10))
        self.root.minsize(1050, 650)
        self.root.configure(bg=BG)
        self.root.protocol("WM_DELETE_WINDOW", self.close)
        style = ttk.Style()
        style.theme_use("clam")
        style.configure("TFrame", background=BG)
        style.configure("TLabel", background=BG, foreground=INK, font=("Segoe UI", 11))
        style.configure("TButton", font=("Segoe UI", 11, "bold"), padding=10,
                        background=PANEL, foreground=INK, bordercolor=BORDER,
                        lightcolor=PANEL, darkcolor=PANEL)
        style.map("TButton", background=[("active", "#243956")], foreground=[("active", BLUE)])
        style.configure("Accent.TButton", background=BLUE, foreground=BG, bordercolor=BLUE)
        style.map("Accent.TButton", background=[("active", VIOLET)], foreground=[("active", BG)])
        style.configure("TEntry", fieldbackground=PANEL, foreground=INK, insertcolor=INK,
                        bordercolor=BORDER, padding=9)
        style.configure("TCombobox", fieldbackground=PANEL, foreground=INK,
                        background=PANEL, arrowcolor=BLUE, padding=8)
        style.map("TCombobox", fieldbackground=[("readonly", PANEL)], foreground=[("readonly", INK)])
        style.configure("TRadiobutton", background=BG, foreground=MUTED, padding=4)
        style.map("TRadiobutton", foreground=[("selected", BLUE), ("active", INK)],
                  background=[("active", PANEL)])
        style.configure("Vertical.TScrollbar", background=PANEL, troughcolor=BG, arrowcolor=BLUE)
        style.configure("Treeview", font=("Segoe UI", 11), rowheight=32,
                        background=PANEL, fieldbackground=PANEL, foreground=INK)
        self.header = ttk.Frame(self.root, padding=(22, 14))
        self.header.pack(fill="x")
        tk.Label(self.header, text="SC", font=("Segoe UI", 19, "bold"), bg=BLUE, fg=BG, padx=10, pady=5).pack(side="left", padx=(0, 12))
        ttk.Label(self.header, text="SmartClass Pro", font=("Segoe UI", 25, "bold")).pack(side="left")
        tk.Label(self.header, text="●  "+role.upper(), bg=PANEL, fg=GREEN, padx=16, pady=9,
                 font=("Segoe UI", 11, "bold")).pack(side="right")
        tk.Frame(self.root, bg=BORDER, height=1).pack(fill="x")
        self.body = ttk.Frame(self.root, padding=(14, 12))
        self.body.pack(fill="both", expand=True)
        self.status = tk.StringVar(value="")
        ttk.Label(self.root, textvariable=self.status, padding=12).pack(fill="x")
        self.login()

    def field(self, label, default="", secret=False):
        ttk.Label(self.body, text=label).pack(anchor="w", pady=(12, 4))
        entry = ttk.Entry(self.body, show="*" if secret else "")
        entry.insert(0, default)
        entry.pack(fill="x")
        return entry

    def login(self):
        ttk.Label(self.body, text="Sinfga kirish", font=("Segoe UI", 20, "bold")).pack(anchor="w")
        if self.role == "admin":
            self.password = self.field("Yangi sinf paroli (kamida 12 belgi)", secret=True)
        else:
            self.address = self.field("O‘qituvchi bergan HTTPS manzil")
            self.name = self.field("Ismingiz")
            self.password = self.field("Ulanish kodi", secret=True)
        ttk.Button(self.body, text="Boshlash", style="Accent.TButton",
                   command=self.connect).pack(anchor="w", pady=20)

    def connect(self):
        password = self.password.get().strip()
        try:
            if self.role == "admin":
                if len(password) < 12:
                    raise ValueError("Parol kamida 12 belgi bo‘lsin.")
                import server
                self.server = server.create_server(self.server_args, password=password)
                threading.Thread(target=self.server.serve_forever, daemon=True).start()
                host, port = self.server.server_address
                self.client = Client(f"{'https' if server.secure else 'http'}://{host}:{port}")
                self.client.request("/login", {"role":"teacher", "password":password})
            else:
                address = self.address.get().strip()
                url = urlsplit(address)
                if not url.hostname or url.username or url.password or url.path not in ("", "/") or url.query or url.fragment:
                    raise ValueError("To‘g‘ri sinf manzilini kiriting.")
                if url.scheme != "https" and not (url.scheme == "http" and url.hostname == "127.0.0.1"):
                    raise ValueError("Tasdiqlangan HTTPS manzil zarur.")
                self.client = Client(address)
                self.client.request("/login", {"role":"student", "name":self.name.get(), "code":password})
        except Exception as exc:
            if self.server:
                self.server.shutdown()
                self.server.server_close()
                self.server = None
            self.status.set(str(exc))
            return
        for child in self.body.winfo_children():
            child.destroy()
        self.status.set("Ulandi")
        if self.role == "admin":
            self.admin_panel()
        else:
            self.user_panel()
        self.refresh()

    def admin_panel(self):
        self.class_data = {"students": [], "groups": [], "history": []}
        self.selected_id = None
        self.started = time.monotonic()
        self.filter = tk.StringVar(value="Barchasi")
        self.search = tk.StringVar()
        sidebar = tk.Frame(self.body, bg="#0d1425", width=180, highlightthickness=1, highlightbackground="#275472")
        sidebar.pack(side="left", fill="y")
        sidebar.pack_propagate(False)
        tk.Label(sidebar, text="▣  SINF NAZORATI", bg="#0d1425", fg=INK,
                 font=("Segoe UI", 13, "bold")).pack(pady=22)
        main = ttk.Frame(self.body, padding=(14, 0))
        main.pack(side="left", fill="both", expand=True)
        self.stats = ttk.Frame(main)
        self.stats.pack(fill="x")
        self.metrics = []
        for title in ("Jami o‘quvchilar", "Onlayn", "Tasdiq kutilmoqda", "Dars sessiyasi"):
            shell = NeonPanel(self.stats, accent=(BLUE,GREEN,AMBER,VIOLET)[len(self.metrics)], padding=12)
            shell.pack(side="left", fill="x", expand=True, padx=3)
            card = shell.content
            tk.Label(card, text=title, bg=PANEL, fg=MUTED).pack(anchor="w")
            value = tk.Label(card, text="0", bg=PANEL, fg=(BLUE, GREEN, AMBER, VIOLET)[len(self.metrics)], font=("Consolas", 24, "bold"))
            value.pack(anchor="w")
            self.metrics.append(value)
        middle = ttk.Frame(main)
        middle.pack(fill="x", pady=12)
        preview_shell = NeonPanel(middle, BLUE, padding=14)
        preview_shell.pack(side="left", fill="both", expand=True, padx=(3, 8))
        preview = preview_shell.content
        tk.Label(preview, text="Tanlangan o‘quvchi", bg=PANEL, fg=INK, font=("Segoe UI", 13, "bold")).pack(anchor="w")
        self.preview = tk.Label(preview, text="▣\nO‘quvchini tanlang", bg="#10253d", fg=BLUE,
                                font=("Segoe UI", 18, "bold"), height=5, wraplength=350)
        self.preview.pack(fill="both", expand=True, pady=8)
        self.code = tk.Label(preview, text="", bg=PANEL, fg=BLUE)
        self.code.pack(anchor="w")
        actions = ttk.Frame(middle)
        actions.pack(side="left", fill="both", expand=True)
        commands = [
            ("✓ Tasdiqlash", self.approve_selected), ("＋ Guruh yaratish", self.group_dialog),
            ("✉ Xabar yuborish", lambda: self.compose("message")), ("↗ Havola yuborish", lambda: self.compose("link")),
            ("▤ Topshiriq", lambda: self.compose("task")), ("▣ TXT fayl", lambda: self.compose("textfile")),
            ("↗ Barchaga havola", lambda: self.compose("link", True)), ("▥ Hisobot", self.report_dialog),
        ]
        for i, (label, command) in enumerate(commands):
            icon, title = label.split(" ", 1)
            accent = (VIOLET, "#ff75c8", BLUE, "#54a7ff")[i % 4]
            button = NeonTile(actions, title, command, accent, icon)
            button.grid(row=i//4, column=i%4, sticky="nsew", padx=4, pady=4)
        for i in range(4):
            actions.columnconfigure(i, weight=1)
        for i in range(2):
            actions.rowconfigure(i, weight=1)
        roster_shell = NeonPanel(main, "#a96dff", padding=14)
        roster_shell.pack(fill="both", expand=True)
        roster = tk.Frame(roster_shell.content, bg=BG, padx=8, pady=8)
        roster.pack(fill="both", expand=True)
        toolbar = tk.Frame(roster, bg=BG)
        toolbar.pack(fill="x")
        self.roster_title = tk.Label(toolbar, text="O‘quvchilar (0)", bg=BG, fg=INK, font=("Segoe UI", 15, "bold"))
        self.roster_title.pack(side="left")
        ttk.Entry(toolbar, textvariable=self.search, width=22).pack(side="right", padx=5)
        for label in ("Barchasi", "Onlayn", "Kutilmoqda", "Oflayn"):
            ttk.Radiobutton(toolbar, text=label, value=label, variable=self.filter, command=self.render_cards).pack(side="right", padx=4)
        self.canvas = tk.Canvas(roster, bg=BG, highlightthickness=0)
        scroll = ttk.Scrollbar(roster, orient="vertical", command=self.canvas.yview)
        scroll.pack(side="right", fill="y")
        self.canvas.pack(fill="both", expand=True, pady=10)
        self.canvas.configure(yscrollcommand=scroll.set)
        self.cards = tk.Frame(self.canvas, bg=BG)
        window = self.canvas.create_window((0, 0), window=self.cards, anchor="nw")
        self.canvas.bind("<Configure>", lambda e: self.canvas.itemconfigure(window, width=e.width))
        self.cards.bind("<Configure>", lambda e: self.canvas.configure(scrollregion=self.canvas.bbox("all")))
        self.search.trace_add("write", lambda *_: self.render_cards())
        bottom = tk.Frame(roster, bg=BG)
        bottom.pack(fill="x")
        for label, command in (("Barchaga xabar", lambda: self.compose("message", True)),
                               ("Barchaga topshiriq", lambda: self.compose("task", True)),
                               ("Barchaga havola", lambda: self.compose("link", True))):
            ttk.Button(bottom, text=label, command=command, style="Accent.TButton").pack(side="right", padx=4)
        for label, command in (("⌂ Bosh panel", lambda: self.set_filter("Barchasi")),
                               ("♙ O‘quvchilar", lambda: self.set_filter("Barchasi")),
                               ("▣ Onlayn qurilmalar", lambda: self.set_filter("Onlayn")),
                               ("＋ Guruhlar", self.group_dialog), ("✉ Xabarlar", lambda: self.compose("message")),
                               ("▥ Hisobot", self.report_dialog)):
            tk.Button(sidebar, text=label, command=command, bg=PANEL, fg=INK, anchor="w", activebackground="#203657", activeforeground=BLUE,
                      relief="flat", padx=12, pady=12, font=("Segoe UI", 11, "bold")).pack(fill="x", padx=8, pady=3)
        self.render_cards()

    def set_filter(self, value):
        self.filter.set(value)
        self.render_cards()

    def device_status(self, device):
        if not device["approved"]:
            return "Kutilmoqda"
        return "Onlayn" if time.time()-device["last"] < 15 else "Oflayn"

    def render_cards(self):
        for child in self.cards.winfo_children():
            child.destroy()
        term = self.search.get().casefold()
        devices = [d for d in self.class_data["students"] if term in d["name"].casefold()
                   and (self.filter.get()=="Barchasi" or self.device_status(d)==self.filter.get())]
        for n, d in enumerate(devices):
            status = self.device_status(d)
            card = tk.Frame(self.cards, bg=PANEL, highlightthickness=2,
                            highlightbackground=BLUE if d["id"]==self.selected_id else BORDER, padx=4, pady=4)
            card.grid(row=n//6, column=n%6, padx=5, pady=5, sticky="nsew")
            tile = tk.Label(card, text="▣\n"+status, bg="#0d3036" if status=="Onlayn" else "#20283b",
                            fg=GREEN if status=="Onlayn" else AMBER if status=="Kutilmoqda" else MUTED, height=3, font=("Segoe UI", 12, "bold"))
            tile.pack(fill="x")
            name = tk.Label(card, text=d["name"], bg=PANEL, fg=INK, anchor="w", font=("Segoe UI", 10, "bold"))
            name.pack(fill="x", pady=4)
            for element in (card, tile, name):
                element.bind("<Button-1>", lambda e, ident=d["id"]: self.select_device(ident))
        for col in range(6):
            self.cards.columnconfigure(col, weight=1, uniform="device")
        if not devices:
            text = "Qidiruv bo‘yicha natija yo‘q" if self.class_data["students"] else "Hozircha o‘quvchilar yo‘q"
            empty = tk.Frame(self.cards, bg=PANEL, highlightthickness=1, highlightbackground=BORDER)
            empty.grid(row=0, column=0, columnspan=6, sticky="ew", pady=12, padx=8)
            tk.Label(empty,text="▣",fg=BLUE,bg=PANEL,font=("Segoe UI",32)).pack(pady=(30,6))
            tk.Label(empty,text=text,fg=INK,bg=PANEL,font=("Segoe UI",17,"bold")).pack()
            tk.Label(empty,text="Ulanish kodi orqali sinfga qo‘shiling.",fg=MUTED,bg=PANEL).pack(pady=(8,30))
        self.roster_title.configure(text=f"O‘quvchilar ({len(devices)})")
        selected = next((d for d in self.class_data["students"] if d["id"]==self.selected_id), None)
        self.preview.configure(text=f"▣\n{selected['name']}\n{self.device_status(selected)}  •  {selected['group'] or 'Guruhsiz'}" if selected else "▣\nO‘quvchini tanlang")

    def select_device(self, ident):
        self.selected_id = ident
        self.render_cards()

    def approve_selected(self):
        if not self.selected_id:
            self.status.set("O‘quvchini tanlang.")
            return
        device = next(d for d in self.class_data["students"] if d["id"]==self.selected_id)
        self.update_action("/approve", {"id":self.selected_id, "group":device["group"]})

    def group_dialog(self):
        name = simpledialog.askstring("Guruh", "Yangi guruh nomi:", parent=self.root)
        if name and name.strip() and self.update_action("/group", {"name":name}) and self.selected_id:
            if messagebox.askyesno("Guruh", "Tanlangan o‘quvchini shu guruhga qo‘shamizmi?", parent=self.root):
                self.update_action("/approve", {"id":self.selected_id,"group":name.strip()[:80]})

    def compose(self, kind, everyone=False):
        dialog = tk.Toplevel(self.root)
        dialog.title({"message":"Xabar yuborish","task":"Topshiriq yuborish","link":"Havola yuborish","textfile":"TXT fayl yuborish"}[kind])
        dialog.geometry("500x340")
        dialog.configure(bg=BG)
        frame = ttk.Frame(dialog,padding=20)
        frame.pack(fill="both",expand=True)
        targets = [("all","Barcha o‘quvchilar")]+[("group:"+g,g) for g in self.class_data["groups"]]+[(d["id"],d["name"]) for d in self.class_data["students"] if d["approved"]]
        ttk.Label(frame,text="Qabul qiluvchi").pack(anchor="w")
        target = ttk.Combobox(frame,state="readonly",values=[label for _,label in targets])
        target.current(0 if everyone else next((i for i,t in enumerate(targets) if t[0]==self.selected_id),0))
        target.pack(fill="x",pady=7)
        content = tk.Text(frame,height=7,wrap="word",bg=PANEL,fg=INK,insertbackground=BLUE,relief="flat",padx=10,pady=10)
        content.pack(fill="both",expand=True)
        if kind=="textfile":
            def choose():
                path = filedialog.askopenfilename(parent=dialog,filetypes=[("TXT","*.txt")])
                if path:
                    try:
                        if Path(path).stat().st_size>10000:
                            raise ValueError("TXT fayl 10 KB dan oshmasin.")
                        value=Path(path).read_text(encoding="utf-8")
                        content.delete("1.0","end")
                        content.insert("1.0",value)
                    except Exception as exc:
                        messagebox.showerror("TXT",str(exc),parent=dialog)
            ttk.Button(frame,text="TXT tanlash",command=choose).pack(fill="x")
        def submit():
            if self.update_action("/send",{"target":targets[target.current()][0],"kind":kind,"content":content.get("1.0","end-1c")}):
                dialog.destroy()
        ttk.Button(frame,text="Yuborish",command=submit,style="Accent.TButton").pack(fill="x",pady=10)

    def report_dialog(self):
        dialog=tk.Toplevel(self.root)
        dialog.title("Amallar tarixi")
        dialog.geometry("760x450")
        dialog.configure(bg=BG)
        history=tk.Listbox(dialog,bg=PANEL,fg=INK)
        history.pack(fill="both",expand=True,padx=16,pady=16)
        for entry in reversed(self.class_data["history"]):
            history.insert("end",entry["time"]+"  "+entry["event"])

    def user_panel(self):
        self.user_status = ttk.Label(self.body,font=("Segoe UI",17,"bold"))
        self.user_status.pack(anchor="w",pady=(0,12))
        ttk.Label(self.body,text="Kelgan xabarlar va topshiriqlar").pack(anchor="w")
        self.inbox = tk.Listbox(self.body,bg=PANEL,fg=INK,selectmode="browse")
        self.inbox.pack(fill="both",expand=True,pady=10)
        self.detail = tk.Text(self.body,height=8,bg=PANEL,fg=INK,wrap="word",state="disabled")
        self.detail.pack(fill="x")
        self.inbox.bind("<<ListboxSelect>>",self.show_message)
        ttk.Button(self.body,text="TXT faylni saqlash",command=self.save_file).pack(anchor="w",pady=8)
        self.messages = []

    def show_message(self,event=None):
        selection=self.inbox.curselection()
        if selection:
            self.detail.configure(state="normal")
            self.detail.delete("1.0","end")
            self.detail.insert("1.0",self.messages[selection[0]]["content"])
            self.detail.configure(state="disabled")

    def save_file(self):
        selection=self.inbox.curselection()
        if not selection or self.messages[selection[0]]["kind"] != "textfile":
            self.status.set("TXT xabarni tanlang.")
            return
        path=filedialog.asksaveasfilename(defaultextension=".txt",filetypes=[("TXT","*.txt")])
        if path:
            Path(path).write_text(self.messages[selection[0]]["content"],encoding="utf-8")

    def update_action(self,path,data):
        try:
            self.client.request(path,data)
            self.status.set("Saqlandi")
            return True
        except Exception as exc:
            self.status.set(str(exc))
            return False

    def refresh(self):
        try:
            data=self.client.request("/state")
            if self.role=="admin":
                self.class_data=data
                self.code.configure(text="Ulanish kodi: "+data["code"])
                devices=data["students"]
                elapsed=int(time.monotonic()-self.started)
                values=(len(devices),sum(self.device_status(d)=="Onlayn" for d in devices),
                        sum(not d["approved"] for d in devices),f"{elapsed//3600:02}:{elapsed//60%60:02}:{elapsed%60:02}")
                for label,value in zip(self.metrics,values):
                    label.configure(text=str(value))
                self.render_cards()
            else:
                self.user_status.configure(text=data["student"]["name"]+" • "+("Tasdiqlangan" if data["student"]["approved"] else "Tasdiq kutilmoqda"))
                if data["messages"]!=self.messages:
                    self.messages=data["messages"]
                    self.inbox.delete(0,"end")
                    for m in self.messages:
                        self.inbox.insert("end",m["kind"]+"  •  "+m["content"][:80].replace("\n"," "))
            self.status.set("Ulandi")
        except Exception as exc:
            self.status.set("Ulanish xatosi: "+str(exc))
        self.root.after(4000,self.refresh)

    def close(self):
        if self.server:
            self.server.shutdown()
            self.server.server_close()
        self.root.destroy()


def run(role, server_args=None):
    Desktop(role, server_args).root.mainloop()
