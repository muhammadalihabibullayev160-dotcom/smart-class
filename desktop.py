"""Native Windows classroom messaging interface."""
import json
import threading
import time
import tkinter as tk
from tkinter import ttk, filedialog
from pathlib import Path
from urllib.request import build_opener, HTTPCookieProcessor, Request
from urllib.parse import urlsplit
from http.cookiejar import CookieJar

BG = "#0b1220"
PANEL = "#142034"
INK = "#e7eefb"
BLUE = "#437dff"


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
        self.root.geometry("1100x720")
        self.root.minsize(760, 540)
        self.root.configure(bg=BG)
        self.root.protocol("WM_DELETE_WINDOW", self.close)
        style = ttk.Style()
        style.theme_use("clam")
        style.configure("TFrame", background=BG)
        style.configure("TLabel", background=BG, foreground=INK, font=("Segoe UI", 11))
        style.configure("TButton", font=("Segoe UI", 11), padding=9)
        style.configure("Accent.TButton", background=BLUE, foreground="white")
        style.configure("Treeview", font=("Segoe UI", 11), rowheight=32,
                        background=PANEL, fieldbackground=PANEL, foreground=INK)
        self.header = ttk.Frame(self.root, padding=22)
        self.header.pack(fill="x")
        ttk.Label(self.header, text="SmartClass Pro", font=("Segoe UI", 25, "bold")).pack(side="left")
        ttk.Label(self.header, text=role.upper()).pack(side="right")
        self.body = ttk.Frame(self.root, padding=22)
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
        self.code = ttk.Label(self.body, font=("Segoe UI", 16, "bold"))
        self.code.pack(anchor="w", pady=(0, 12))
        columns = ttk.Panedwindow(self.body, orient="horizontal")
        columns.pack(fill="both", expand=True)
        left = ttk.Frame(columns, padding=10)
        right = ttk.Frame(columns, padding=10)
        columns.add(left, weight=3)
        columns.add(right, weight=2)
        ttk.Label(left, text="O‘quvchilar", font=("Segoe UI", 17, "bold")).pack(anchor="w")
        self.devices = ttk.Treeview(left, columns=("name","status","group"), show="headings", selectmode="browse")
        for col, title in (("name","Ism"),("status","Holat"),("group","Guruh")):
            self.devices.heading(col,text=title)
            self.devices.column(col,width=130)
        self.devices.pack(fill="both", expand=True, pady=8)
        self.group = ttk.Combobox(left,state="readonly")
        self.group.pack(fill="x")
        ttk.Button(left,text="Tanlangan o‘quvchini tasdiqlash",command=self.approve).pack(fill="x",pady=5)
        self.new_group = ttk.Entry(left)
        self.new_group.pack(fill="x",pady=(12,0))
        ttk.Button(left,text="Guruh yaratish",command=self.create_group).pack(fill="x")
        ttk.Label(right,text="Yuborish",font=("Segoe UI",17,"bold")).pack(anchor="w")
        self.target = ttk.Combobox(right,state="readonly")
        self.target.pack(fill="x",pady=5)
        self.kind = ttk.Combobox(right,state="readonly",values=("Xabar","Topshiriq","Havola","TXT"))
        self.kind.current(0)
        self.kind.pack(fill="x")
        self.message = tk.Text(right,height=7,bg=PANEL,fg=INK,insertbackground=INK,wrap="word")
        self.message.pack(fill="x",pady=8)
        ttk.Button(right,text="TXT tanlash",command=self.choose_file).pack(fill="x")
        ttk.Button(right,text="Yuborish",style="Accent.TButton",command=self.send).pack(fill="x",pady=5)
        ttk.Label(right,text="Amallar tarixi").pack(anchor="w",pady=(12,5))
        self.history = tk.Listbox(right,bg=PANEL,fg=INK,borderwidth=0)
        self.history.pack(fill="both",expand=True)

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

    def approve(self):
        rows=self.devices.selection()
        if rows:
            self.update_action("/approve",{"id":rows[0],"group":self.group.get()})

    def create_group(self):
        if self.update_action("/group",{"name":self.new_group.get()}):
            self.new_group.delete(0,"end")

    def choose_file(self):
        path=filedialog.askopenfilename(filetypes=[("TXT","*.txt")])
        if path:
            try:
                if Path(path).stat().st_size>10000:
                    raise ValueError("TXT fayl 10 KB dan kichik bo‘lsin.")
                content=Path(path).read_text(encoding="utf-8")
                self.kind.current(3)
                self.message.delete("1.0","end")
                self.message.insert("1.0",content)
            except Exception as exc:
                self.status.set(str(exc))

    def send(self):
        index=self.target.current()
        if index<0:
            return
        kind=("message","task","link","textfile")[self.kind.current()]
        if self.update_action("/send",{"target":self.targets[index][0],"kind":kind,
                                       "content":self.message.get("1.0","end-1c")}):
            self.message.delete("1.0","end")

    def refresh(self):
        try:
            data=self.client.request("/state")
            if self.role=="admin":
                self.code.configure(text="Ulanish kodi: "+data["code"])
                existing=set(self.devices.get_children())
                for device in data["students"]:
                    ident=device["id"]
                    status=("Faol" if time.time()-device["last"]<15 else "Oflayn") if device["approved"] else "Tasdiq kutilmoqda"
                    values=(device["name"],status,device["group"])
                    if ident in existing:
                        self.devices.item(ident,values=values)
                        existing.remove(ident)
                    else:
                        self.devices.insert("","end",iid=ident,values=values)
                for ident in existing:
                    self.devices.delete(ident)
                self.group["values"]=["",*data["groups"]]
                old=self.target.current()
                previous=self.targets[old][0] if hasattr(self,"targets") and old>=0 else "all"
                self.targets=[("all","Barcha o‘quvchilar")]+[("group:"+g,g) for g in data["groups"]]+[(s["id"],s["name"]) for s in data["students"] if s["approved"]]
                self.target["values"]=[label for _,label in self.targets]
                self.target.current(next((i for i,t in enumerate(self.targets) if t[0]==previous),0))
                self.history.delete(0,"end")
                for h in reversed(data["history"]):
                    self.history.insert("end",h["time"]+"  "+h["event"])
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
