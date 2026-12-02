import tkinter as tk
from tkinter import messagebox
from urllib.parse import urlsplit
import webbrowser

def join():
    address = entry.get().strip()
    try:
        url = urlsplit(address)
        if not url.hostname or url.username or url.password or url.path not in ('', '/'):
            raise ValueError()
        if url.scheme != 'https' and not (url.scheme == 'http' and url.hostname == '127.0.0.1'):
            raise ValueError()
    except ValueError:
        messagebox.showerror('SmartClass Pro', 'Tasdiqlangan HTTPS sinf manzilini kiriting.')
        return
    webbrowser.open(address)

root = tk.Tk()
root.title('SmartClass Pro — O‘quvchi')
root.geometry('520x240')
root.configure(bg='#142034')
tk.Label(root, text='SmartClass Pro', font=('Segoe UI', 24, 'bold'), fg='white', bg='#142034').pack(pady=16)
tk.Label(root, text='O‘qituvchi bergan sinf manzili', fg='white', bg='#142034').pack()
entry = tk.Entry(root, width=50, font=('Segoe UI', 12))
entry.pack(pady=10)
tk.Button(root, text='Sinfga kirish', command=join, bg='#437dff', fg='white', padx=20, pady=8).pack()
root.mainloop()
