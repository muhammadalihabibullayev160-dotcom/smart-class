"""Native Windows classroom messaging interface."""
import base64
import json
import csv
import secrets
import threading
import time
import tkinter as tk
from tkinter import ttk, filedialog, simpledialog, messagebox
from pathlib import Path
from urllib.request import build_opener, HTTPCookieProcessor, Request
from urllib.parse import urlsplit
from http.cookiejar import CookieJar

BG = "#071324"
PANEL = "#142b48"
INK = "#edf6ff"
BLUE = "#00e5ff"
VIOLET = "#d18aff"
MUTED = "#91a6c4"
BORDER = "#42648c"
GREEN = "#46f2b0"
AMBER = "#ffc66d"


def rounded(canvas, x1, y1, x2, y2, radius, **options):
    canvas.create_polygon(x1+radius,y1,x2-radius,y1,x2,y1,x2,y1+radius,
                          x2,y2-radius,x2,y2,x2-radius,y2,x1+radius,y2,
                          x1,y2,x1,y2-radius,x1,y1+radius,x1,y1,
                          smooth=True, **options)


class Surface(tk.Frame):
    def __init__(self, parent, accent=BLUE, padding=12):
        super().__init__(parent, bg=BG)
        self.accent = accent
        self.surface = tk.Canvas(self, bg=BG, highlightthickness=0)
        self.surface.place(relwidth=1, relheight=1)
        self.content = tk.Frame(self, bg=PANEL)
        self.content.pack(fill="both", expand=True, padx=padding, pady=padding)
        self.bind("<Configure>", self.paint)

    def paint(self, event):
        self.surface.delete("all")
        if event.width>30 and event.height>30:
            rounded(self.surface,2,2,event.width-2,event.height-2,15,fill=PANEL,outline="#29496a",width=5)
            rounded(self.surface,5,5,event.width-5,event.height-5,12,fill=PANEL,outline=self.accent,width=2)


class ActionTile(tk.Canvas):
    def __init__(self, parent, label, command, accent, icon):
        super().__init__(parent,bg=BG,highlightthickness=0,width=130,height=100,
                         cursor="hand2",takefocus=True)
        self.label,self.command,self.accent,self.icon=label,command,accent,icon
        self.hover=False
        self.bind("<Configure>",self.draw)
        self.bind("<Enter>",lambda e:self.set_hover(True))
        self.bind("<Leave>",lambda e:self.set_hover(False))
        self.bind("<Button-1>",lambda e:self.command())
        self.bind("<Return>",lambda e:self.command())
        self.bind("<space>",lambda e:self.command())
        self.bind("<FocusIn>",self.draw)
        self.bind("<FocusOut>",self.draw)

    def set_hover(self,value):
        self.hover=value
        self.draw()

    def draw(self,event=None):
        self.delete("all")
        w,h=self.winfo_width(),self.winfo_height()
        if w<24 or h<24:
            return
        fill="#234767" if self.hover else "#102b47" if self.accent==BLUE else "#302044"
        rounded(self,2,2,w-2,h-2,15,fill=fill,outline=self.accent,width=3 if self.hover or self.focus_get()==self else 2)
        self.create_text(w/2,h*.32,text=self.icon,fill=self.accent,font=("Segoe UI",25,"bold"))
        self.create_text(w/2,h*.74,text=self.label,fill=INK,width=max(20,w-18),font=("Segoe UI",11,"bold"))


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
        self.root.title("SmartClass Pro v1.2 — " + ("Admin" if role == "admin" else "User"))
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
        style.configure("TRadiobutton", background="#e6effb", foreground="#183a61", padding=4)
        style.map("TRadiobutton", foreground=[("selected", BLUE), ("active", INK)],
                  background=[("active", "#d2e6ff")])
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
            ttk.Label(self.body, text="Yangi dars sessiyasini boshlang. Sessiya uchun alohida maxfiy kalit avtomatik yaratiladi.").pack(anchor="w", pady=12)
        else:
            self.address = self.field("O‘qituvchidan olingan taklif havolasi", secret=True)
            self.name = self.field("Ismingiz")
        ttk.Button(self.body, text="Boshlash", style="Accent.TButton",
                   command=self.connect).pack(anchor="w", pady=20)

    def connect(self):
        try:
            if self.role == "admin":
                password = secrets.token_urlsafe(32)
                import server
                self.server = server.create_server(self.server_args, password=password)
                threading.Thread(target=self.server.serve_forever, daemon=True).start()
                host, port = self.server.server_address
                self.client = Client(f"{'https' if server.secure else 'http'}://{host}:{port}")
                self.client.request("/login", {"role":"teacher", "password":password})
            else:
                address = self.address.get().strip()
                url = urlsplit(address)
                if not url.hostname or url.username or url.password or url.path not in ("", "/") or url.query or not url.fragment:
                    raise ValueError("To‘g‘ri sinf manzilini kiriting.")
                if url.scheme != "https" and not (url.scheme == "http" and url.hostname == "127.0.0.1"):
                    raise ValueError("Tasdiqlangan HTTPS manzil zarur.")
                self.client = Client(url._replace(fragment="").geturl())
                self.client.request("/login", {"role":"student", "name":self.name.get(), "code":url.fragment})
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
        sidebar = tk.Frame(self.body, bg="#0e2445", width=180, highlightthickness=1, highlightbackground="#28466d")
        sidebar.pack(side="left", fill="y")
        sidebar.pack_propagate(False)
        tk.Label(sidebar, text="▣  SINF NAZORATI", bg="#0e2445", fg=INK,
                 font=("Segoe UI", 13, "bold")).pack(pady=22)
        main = ttk.Frame(self.body, padding=(14, 0))
        main.pack(side="left", fill="both", expand=True)
        self.stats = ttk.Frame(main)
        self.stats.pack(fill="x")
        self.metrics = []
        for title in ("Jami o‘quvchilar", "Onlayn", "Tasdiq kutilmoqda", "Dars sessiyasi"):
            shell = Surface(self.stats, accent=(BLUE,GREEN,AMBER,VIOLET)[len(self.metrics)], padding=12)
            shell.pack(side="left", fill="x", expand=True, padx=3)
            card = shell.content
            tk.Label(card, text=title, bg=PANEL, fg=MUTED).pack(anchor="w")
            value = tk.Label(card, text="0", bg=PANEL, fg=(BLUE, GREEN, AMBER, VIOLET)[len(self.metrics)], font=("Segoe UI", 24, "bold"))
            value.pack(anchor="w")
            self.metrics.append(value)
        middle = ttk.Frame(main)
        middle.pack(fill="x", pady=12)
        preview_shell = Surface(middle, BLUE, padding=14)
        preview_shell.pack(side="left", fill="both", expand=True, padx=(3, 8))
        preview = preview_shell.content
        tk.Label(preview, text="Tanlangan o‘quvchi", bg=PANEL, fg=INK, font=("Segoe UI", 13, "bold")).pack(anchor="w")
        self.preview = tk.Label(preview, text="▣\nO‘quvchini tanlang", bg="#195c94", fg=INK,
                                font=("Segoe UI", 18, "bold"), height=5, wraplength=350)
        self.preview.pack(fill="both", expand=True, pady=8)
        self.code = tk.Label(preview, text="", bg=PANEL, fg=BLUE)
        self.code.pack(anchor="w")
        ttk.Button(preview, text="Taklif havolasini nusxalash", command=self.copy_invite).pack(anchor="w", pady=(5,0))
        actions = ttk.Frame(middle)
        actions.pack(side="left", fill="both", expand=True)
        commands = [
            ("✓ Tasdiqlash", self.approve_selected), ("＋ Guruh yaratish", self.group_dialog),
            ("✉ Xabar yuborish", lambda: self.compose("message")), ("↗ Havola yuborish", lambda: self.compose("link")),
            ("▤ Topshiriq", lambda: self.compose("task")), ("▣ Fayl yuborish", lambda: self.compose("attachment")),
            ("↗ Barchaga havola", lambda: self.compose("link", True)), ("▥ Hisobot", self.report_dialog),
        ]
        for i, (label, command) in enumerate(commands):
            icon, title = label.split(" ", 1)
            accent = (BLUE,VIOLET,BLUE,VIOLET)[i % 4]
            button = ActionTile(actions, title, command, accent, icon)
            button.grid(row=i//4, column=i%4, sticky="nsew", padx=4, pady=4)
        for i in range(4):
            actions.columnconfigure(i, weight=1)
        for i in range(2):
            actions.rowconfigure(i, weight=1)
        roster_shell = Surface(main, BLUE, padding=5)
        roster_shell.pack(fill="both", expand=True)
        roster = tk.Frame(roster_shell.content, bg="#e6effb", padx=12, pady=10)
        roster.pack(fill="both", expand=True)
        toolbar = tk.Frame(roster, bg="#e6effb")
        toolbar.pack(fill="x")
        self.roster_title = tk.Label(toolbar, text="O‘quvchilar (0)", bg="#e6effb", fg="#102747", font=("Segoe UI", 15, "bold"))
        self.roster_title.pack(side="left")
        ttk.Entry(toolbar, textvariable=self.search, width=22).pack(side="right", padx=5)
        for label in ("Barchasi", "Onlayn", "Kutilmoqda", "Oflayn"):
            ttk.Radiobutton(toolbar, text=label, value=label, variable=self.filter, command=self.render_cards).pack(side="right", padx=4)
        self.canvas = tk.Canvas(roster, bg="#e6effb", highlightthickness=0)
        scroll = ttk.Scrollbar(roster, orient="vertical", command=self.canvas.yview)
        scroll.pack(side="right", fill="y")
        self.canvas.pack(fill="both", expand=True, pady=10)
        self.canvas.configure(yscrollcommand=scroll.set)
        self.cards = tk.Frame(self.canvas, bg="#e6effb")
        window = self.canvas.create_window((0, 0), window=self.cards, anchor="nw")
        self.canvas.bind("<Configure>", lambda e: self.canvas.itemconfigure(window, width=e.width))
        self.cards.bind("<Configure>", lambda e: self.canvas.configure(scrollregion=self.canvas.bbox("all")))
        self.search.trace_add("write", lambda *_: self.render_cards())
        bottom = tk.Frame(roster, bg="#e6effb")
        bottom.pack(fill="x")
        for label, command in (("Barchaga fayl", lambda: self.compose("attachment", True)),
                               ("Barchaga xabar", lambda: self.compose("message", True)),
                               ("Barchaga topshiriq", lambda: self.compose("task", True)),
                               ("Barchaga havola", lambda: self.compose("link", True))):
            ttk.Button(bottom, text=label, command=command, style="Accent.TButton").pack(side="right", padx=4)
        for label, command in (("⌂ Bosh panel", lambda: self.set_filter("Barchasi")),
                               ("♙ O‘quvchilar", lambda: self.set_filter("Barchasi")),
                               ("▣ Onlayn qurilmalar", lambda: self.set_filter("Onlayn")),
                               ("＋ Guruhlar", self.group_dialog), ("✉ Xabarlar", lambda: self.compose("message")),
                               ("▥ Hisobot", self.report_dialog), ("↪ Chiqish so‘rovlari", self.leave_dialog)):
            tk.Button(sidebar, text=label, command=command, bg=PANEL, fg=INK, anchor="w", activebackground="#203657", activeforeground=BLUE,
                      relief="flat", padx=12, pady=12, font=("Segoe UI", 11, "bold")).pack(fill="x", padx=8, pady=3)
        self.render_cards()

    def copy_invite(self):
        code = self.class_data.get("code")
        if not code:
            self.status.set("Sinf hali tayyor emas.")
            return
        self.root.clipboard_clear()
        self.root.clipboard_append(self.client.address + "/#" + code)
        self.status.set("Taklif havolasi nusxalandi.")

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
            card = tk.Frame(self.cards, bg="#ffffff", highlightthickness=2,
                            highlightbackground=BLUE if d["id"]==self.selected_id else "#c6d9ef", padx=4, pady=4)
            card.grid(row=n//8, column=n%8, padx=5, pady=5, sticky="nsew")
            tile = tk.Label(card, text="▣\n"+status, bg="#2169aa" if status=="Onlayn" else "#526985",
                            fg="#c6ffe7" if status=="Onlayn" else "#ffe2a6" if status=="Kutilmoqda" else "#e4edf8", height=3, font=("Segoe UI", 12, "bold"))
            tile.pack(fill="x")
            if d.get("leave") == "pending":
                tk.Label(card,text="Chiqish so‘rovi",bg="#ffffff",fg="#a35b00").pack(fill="x")
            name = tk.Label(card, text=d["name"], bg="#ffffff", fg="#102747", anchor="w", font=("Segoe UI", 10, "bold"))
            name.pack(fill="x", pady=4)
            for element in (card, tile, name):
                element.bind("<Button-1>", lambda e, ident=d["id"]: self.select_device(ident))
        for col in range(8):
            self.cards.columnconfigure(col, weight=1, uniform="device")
        if not devices:
            text = "Qidiruv bo‘yicha natija yo‘q" if self.class_data["students"] else "Hozircha o‘quvchilar yo‘q"
            empty = tk.Frame(self.cards,bg="#f4f8ff",highlightthickness=1,highlightbackground="#c6d9ef")
            empty.grid(row=0, column=0, columnspan=8, sticky="ew", pady=12, padx=8)
            tk.Label(empty,text="▣",fg="#347abb",bg="#f4f8ff",font=("Segoe UI",32)).pack(pady=(30,6))
            tk.Label(empty,text=text,fg="#102747",bg="#f4f8ff",font=("Segoe UI",17,"bold")).pack()
            tk.Label(empty,text="O‘qituvchining taklif havolasi orqali sinfga qo‘shiling.",fg="#537397",bg="#f4f8ff").pack(pady=(8,30))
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
        dialog.title({"message":"Xabar yuborish","task":"Topshiriq yuborish","link":"Havola yuborish","textfile":"TXT fayl yuborish","attachment":"Dars fayli yuborish"}[kind])
        dialog.geometry("500x340")
        dialog.configure(bg=BG)
        frame = ttk.Frame(dialog,padding=20)
        frame.pack(fill="both",expand=True)
        targets = [("all","Barcha o‘quvchilar")]+[("group:"+g,g) for g in self.class_data["groups"]]+[(d["id"],d["name"]) for d in self.class_data["students"] if d["approved"]]
        ttk.Label(frame,text="Qabul qiluvchi").pack(anchor="w")
        target = ttk.Combobox(frame,state="readonly",values=[label for _,label in targets])
        target.current(0 if everyone else next((i for i,t in enumerate(targets) if t[0]==self.selected_id),0))
        if everyone:
            target.configure(state="disabled")
        target.pack(fill="x",pady=7)
        content = tk.Text(frame,height=7,wrap="word",bg=PANEL,fg=INK,insertbackground=BLUE,relief="flat",padx=10,pady=10)
        content.pack(fill="both",expand=True)
        attachment = {}
        if kind=="attachment":
            content.configure(state="disabled")
            def pick():
                path = filedialog.askopenfilename(parent=dialog,filetypes=[("Dars materiallari","*.pdf *.png *.jpg *.jpeg *.txt")])
                if not path:
                    return
                try:
                    selected = Path(path)
                    if selected.stat().st_size>1000000:
                        raise ValueError("Fayl 1 MB dan oshmasin.")
                    attachment.update(filename=selected.name,content=base64.b64encode(selected.read_bytes()).decode("ascii"))
                    content.configure(state="normal")
                    content.delete("1.0","end")
                    content.insert("1.0",selected.name)
                    content.configure(state="disabled")
                except Exception as exc:
                    messagebox.showerror("Fayl",str(exc),parent=dialog)
            ttk.Button(frame,text="PDF / rasm / TXT tanlash",command=pick).pack(fill="x")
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
            payload={"target":targets[target.current()][0],"kind":kind,"content":content.get("1.0","end-1c")}
            if kind=="attachment":
                if not attachment:
                    messagebox.showinfo("Fayl","Avval fayl tanlang.",parent=dialog)
                    return
                payload.update(attachment)
            if self.update_action("/send",payload):
                dialog.destroy()
        ttk.Button(frame,text="Yuborish",command=submit,style="Accent.TButton").pack(fill="x",pady=10)

    def report_dialog(self):
        dialog=tk.Toplevel(self.root)
        dialog.title("Amallar tarixi")
        dialog.geometry("760x450")
        dialog.configure(bg=BG)
        ttk.Button(dialog, text="Davomatni CSV faylga saqlash", command=self.export_attendance).pack(anchor="w", padx=16, pady=8)
        history=tk.Listbox(dialog,bg=PANEL,fg=INK)
        history.pack(fill="both",expand=True,padx=16,pady=16)
        for entry in reversed(self.class_data["history"]):
            history.insert("end",entry["time"]+"  "+entry["event"])

    def export_attendance(self):
        path = filedialog.asksaveasfilename(parent=self.root,
            initialfile="SmartClass-davomat.csv", defaultextension=".csv",
            filetypes=[("CSV", "*.csv")])
        if not path:
            return
        def safe_cell(value):
            value = str(value)
            if value.lstrip().startswith(("=", "+", "-", "@", "\t", "\r", "\n")):
                return "'" + value
            return value
        try:
            with open(path, "w", encoding="utf-8-sig", newline="") as output:
                writer = csv.writer(output)
                writer.writerow(["Ism", "Guruh", "Ulanish holati", "Darsdan chiqish so‘rovi"])
                for student in self.class_data["students"]:
                    writer.writerow([safe_cell(student["name"]), safe_cell(student["group"]),
                        self.device_status(student), {"pending":"Kutilmoqda","approved":"Tasdiqlangan",
                            "declined":"Rad etilgan"}.get(student.get("leave"), "")])
            self.status.set("Davomat hisoboti saqlandi.")
        except OSError as exc:
            messagebox.showerror("Hisobot", str(exc), parent=self.root)

    def leave_dialog(self):
        pending = [student for student in self.class_data["students"] if student.get("leave") == "pending"]
        if not pending:
            messagebox.showinfo("Chiqish so‘rovlari", "Yangi so‘rovlar yo‘q.", parent=self.root)
            return
        for student in pending:
            result = messagebox.askyesnocancel("Darsdan chiqish so‘rovi",
                student["name"] + " darsdan chiqishni so‘rayapti. Tasdiqlaysizmi?", parent=self.root)
            if result is None:
                break
            self.update_action("/leave-response", {"id":student["id"],
                "decision":"approved" if result else "declined"})

    def request_leave(self):
        if self.update_action("/leave-request", {}):
            self.leave_status.set("O‘qituvchi javobi kutilmoqda. Oynani istalgan vaqtda yopish mumkin.")

    def user_panel(self):
        self.user_status = ttk.Label(self.body,font=("Segoe UI",17,"bold"))
        self.user_status.pack(anchor="w",pady=(0,12))
        ttk.Label(self.body,text="Kelgan xabarlar va topshiriqlar").pack(anchor="w")
        self.inbox = tk.Listbox(self.body,bg=PANEL,fg=INK,selectmode="browse")
        self.inbox.pack(fill="both",expand=True,pady=10)
        self.detail = tk.Text(self.body,height=8,bg=PANEL,fg=INK,wrap="word",state="disabled")
        self.detail.pack(fill="x")
        self.inbox.bind("<<ListboxSelect>>",self.show_message)
        ttk.Button(self.body,text="Dars faylini saqlash",command=self.save_file).pack(anchor="w",pady=8)
        self.leave_status = tk.StringVar(value="")
        ttk.Label(self.body, textvariable=self.leave_status).pack(anchor="w")
        ttk.Button(self.body, text="Darsdan chiqish so‘rovi", command=self.request_leave).pack(anchor="w", pady=8)
        self.messages = []

    def show_message(self,event=None):
        selection=self.inbox.curselection()
        if selection:
            self.detail.configure(state="normal")
            self.detail.delete("1.0","end")
            message=self.messages[selection[0]]
            self.detail.insert("1.0",message.get("filename",message["content"]))
            self.detail.configure(state="disabled")

    def save_file(self):
        selection=self.inbox.curselection()
        if not selection or self.messages[selection[0]]["kind"] not in ("textfile","attachment"):
            self.status.set("Dars faylini tanlang.")
            return
        message=self.messages[selection[0]]
        filename=message.get("filename","smartclass.txt")
        suffix=Path(filename).suffix.lower()
        path=filedialog.asksaveasfilename(initialfile=filename,defaultextension=suffix,filetypes=[("Dars fayli","*"+suffix)])
        if path:
            try:
                if Path(path).suffix.lower()!=suffix:
                    raise ValueError("Fayl kengaytmasi mos emas.")
                if message["kind"]=="attachment":
                    Path(path).write_bytes(base64.b64decode(message["content"],validate=True))
                else:
                    Path(path).write_text(message["content"],encoding="utf-8")
                self.status.set("Fayl saqlandi.")
            except Exception as exc:
                self.status.set(str(exc))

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
                self.code.configure(text="Sinf manzili: "+self.client.address)
                devices=data["students"]
                elapsed=int(time.monotonic()-self.started)
                values=(len(devices),sum(self.device_status(d)=="Onlayn" for d in devices),
                        sum(not d["approved"] for d in devices),f"{elapsed//3600:02}:{elapsed//60%60:02}:{elapsed%60:02}")
                for label,value in zip(self.metrics,values):
                    label.configure(text=str(value))
                self.render_cards()
            else:
                self.user_status.configure(text=data["student"]["name"]+" • "+("Tasdiqlangan" if data["student"]["approved"] else "Tasdiq kutilmoqda"))
                leave = data["student"].get("leave")
                self.leave_status.set({"pending":"O‘qituvchi javobi kutilmoqda.",
                    "approved":"O‘qituvchi chiqishingizni tasdiqladi.",
                    "declined":"O‘qituvchi so‘rovni rad etdi."}.get(leave,""))
                if data["messages"]!=self.messages:
                    self.messages=data["messages"]
                    self.inbox.delete(0,"end")
                    for m in self.messages:
                        self.inbox.insert("end",m["kind"]+"  •  "+m.get("filename",m["content"])[:80].replace("\n"," "))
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
