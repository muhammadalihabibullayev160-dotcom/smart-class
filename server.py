import base64, binascii, argparse, os, sys, getpass, hashlib, hmac, json, secrets, ssl, threading, time
from pathlib import Path
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer
from http.cookies import SimpleCookie
from urllib.parse import urlsplit

ROOT = Path(__file__).resolve().parent
DATA_ROOT = Path(os.environ.get("LOCALAPPDATA", str(Path.home()))) / "SmartClassPro" if getattr(sys, "frozen", False) else ROOT
DATA_ROOT.mkdir(parents=True, exist_ok=True)

def save():
    tmp = store.with_suffix('.tmp')
    tmp.write_text(json.dumps(data, ensure_ascii=False, indent=2), encoding='utf-8')
    tmp.replace(store)

def log(event):
    data['history'].append({'time': time.strftime('%Y-%m-%d %H:%M:%S'), 'event': event})
    save()

class Handler(BaseHTTPRequestHandler):
    def log_message(self, format, *args):
        if sys.stderr is not None:
            super().log_message(format, *args)

    def reply(self, status, obj, cookie=None):
        body = json.dumps(obj, ensure_ascii=False).encode()
        self.send_response(status)
        self.send_header('Content-Type', 'application/json; charset=utf-8')
        self.send_header('Cache-Control', 'no-store')
        self.send_header('X-Content-Type-Options', 'nosniff')
        if cookie:
            self.send_header('Set-Cookie', f'sc={cookie}; HttpOnly; SameSite=Strict; Path=/' + ('; Secure' if secure else ''))
        self.end_headers()
        self.wfile.write(body)

    def session(self):
        c = SimpleCookie(self.headers.get('Cookie', ''))
        return sessions.get(c['sc'].value) if 'sc' in c else None

    def do_GET(self):
        path = urlsplit(self.path).path
        if path == '/':
            self.send_response(200)
            self.send_header('Content-Type','text/html; charset=utf-8')
            self.send_header('Content-Security-Policy', "default-src 'self'; script-src 'unsafe-inline'; style-src 'unsafe-inline'; connect-src 'self'; object-src 'none'; frame-ancestors 'none'")
            self.end_headers()
            self.wfile.write((ROOT/'index.html').read_bytes())
            return
        if path != '/state':
            return self.reply(404, {})
        with lock:
            s = self.session()
            if not s:
                return self.reply(401, {})
            if s['role'] == 'teacher':
                return self.reply(200, {'role':'teacher','code':code,'students':list(students.values()), **data})
            st = students[s['id']]
            st['last'] = time.time()
            messages = [m for m in data['messages'] if st['approved'] and m['created'] >= st['joined'] and (m['target'] == 'all' or m['target'] == st['id'] or m['target'] == 'group:'+st['group'])]
            return self.reply(200, {'role':'student','student':st,'messages':messages})

    def do_POST(self):
        if self.headers.get('Content-Type') != 'application/json':
            return self.reply(415, {})
        try:
            n = int(self.headers.get('Content-Length','0'))
            if not 0 < n <= 1500000:
                return self.reply(413,{})
            p = json.loads(self.rfile.read(n))
            if not isinstance(p, dict):
                return self.reply(400,{})
        except (ValueError, TypeError):
            return self.reply(400,{})
        with lock:
            if self.path == '/login':
                role = p.get('role')
                if role == 'teacher' and hmac.compare_digest(hashlib.sha256(str(p.get('password','')).encode()).digest(),admin_hash):
                    s = {'role':'teacher'}
                elif role == 'student' and hmac.compare_digest(str(p.get('code','')),code) and str(p.get('name','')).strip():
                    ident = secrets.token_hex(8)
                    students[ident] = {'id':ident,'name':str(p['name'])[:80],'group':'','approved':False,'last':time.time(),'joined':time.time()}
                    s = {'role':'student','id':ident}
                    log('Ulanish so‘rovi: '+students[ident]['name'])
                else:
                    return self.reply(403,{'error':'Ulanish ma’lumotlari xato.'})
                token = secrets.token_urlsafe(32)
                sessions[token] = s
                return self.reply(200,{},token)
            s = self.session()
            if self.path == '/leave-request':
                if not s or s['role'] != 'student':
                    return self.reply(403,{})
                st = students[s['id']]
                if st.get('leave') != 'pending':
                    st['leave'] = 'pending'
                    log('Darsdan chiqish so‘rovi: '+st['name'])
                return self.reply(200,{})
            if not s or s['role'] != 'teacher':
                return self.reply(403,{})
            if self.path == '/leave-response':
                st = students.get(p.get('id'))
                decision = p.get('decision')
                if not st or st.get('leave') != 'pending' or decision not in ('approved','declined'):
                    return self.reply(400,{})
                st['leave'] = decision
                log('Chiqish so‘rovi '+('tasdiqlandi' if decision == 'approved' else 'rad etildi')+': '+st['name'])
                return self.reply(200,{})
            if self.path == '/group':
                name = str(p.get('name','')).strip()[:80]
                if name and name not in data['groups']:
                    data['groups'].append(name); log('Guruh yaratildi: '+name)
            elif self.path == '/approve':
                st = students.get(p.get('id'))
                if not st or p.get('group','') not in [''] + data['groups']:
                    return self.reply(400,{})
                st['approved'] = True; st['group'] = p.get('group',''); log('Tasdiqlandi: '+st['name'])
            elif self.path == '/send':
                target = p.get('target'); kind = p.get('kind'); content = str(p.get('content',''))
                if target not in ['all'] + [x['id'] for x in students.values() if x['approved']] + ['group:'+g for g in data['groups']] or kind not in ['message','task','link','textfile','attachment'] or not content.strip() or len(content)> (1400000 if kind == 'attachment' else 10000):
                    return self.reply(400,{})
                if kind == 'link' and urlsplit(content).scheme not in ['http','https']:
                    return self.reply(400,{})
                message = {'target':target,'kind':kind,'content':content,'created':time.time()}
                if kind == 'attachment':
                    name = str(p.get('filename',''))
                    suffix = Path(name).suffix.lower()
                    if len(name)>120 or name != Path(name).name or any(c in name for c in '/\\:') or suffix not in ('.pdf','.png','.jpg','.jpeg','.txt'):
                        return self.reply(400,{})
                    try:
                        raw = base64.b64decode(content,validate=True)
                    except (ValueError,binascii.Error):
                        return self.reply(400,{})
                    signatures = {'.pdf':b'%PDF-', '.png':b'\x89PNG\r\n\x1a\n', '.jpg':b'\xff\xd8\xff', '.jpeg':b'\xff\xd8\xff'}
                    if not raw or len(raw)>1000000 or (suffix in signatures and not raw.startswith(signatures[suffix])):
                        return self.reply(400,{})
                    if suffix == '.txt':
                        try:
                            raw.decode('utf-8')
                        except UnicodeError:
                            return self.reply(400,{})
                    message['filename'] = name
                data['messages'].append(message); log('Yuborildi: '+kind+' / '+target)
            else:
                return self.reply(404,{})
            return self.reply(200,{})

def create_server(argv=None, password=None):
    global secure, admin_hash, code, lock, store, data, sessions, students
    parser = argparse.ArgumentParser(description='SmartClass Pro classroom server')
    parser.add_argument('--host', default='127.0.0.1')
    parser.add_argument('--port', type=int, default=8765)
    parser.add_argument('--cert')
    parser.add_argument('--key')
    args = parser.parse_args(argv)
    if args.host != '127.0.0.1' and not (args.cert and args.key):
        parser.error('LAN uchun administrator tasdiqlagan TLS sertifikat va kalit kerak.')
    secure = bool(args.cert and args.key)
    if password is None:
        admin = (getpass.getpass('O‘qituvchi uchun yangi maxfiy parol (kamida 12 belgi): ') if sys.stdin.isatty() else sys.stdin.readline()).strip()
    else:
        admin = password.strip()
    if len(admin) < 12:
        raise ValueError('Parol juda qisqa.')
    admin_hash = hashlib.sha256(admin.encode()).digest()
    del admin
    code = secrets.token_urlsafe(12)
    if password is None:
        print('Sinf ulanish kodi:', code, flush=True)
    lock = threading.RLock()
    store = DATA_ROOT / 'classroom.json'
    data = json.loads(store.read_text(encoding='utf-8')) if store.exists() else {'groups': [], 'messages': [], 'history': []}
    sessions = {}
    students = {}
    server = ThreadingHTTPServer((args.host,args.port),Handler)
    if secure:
        ctx = ssl.SSLContext(ssl.PROTOCOL_TLS_SERVER)
        ctx.load_cert_chain(args.cert,args.key)
        server.socket = ctx.wrap_socket(server.socket,server_side=True)
    if password is None:
        print(f'SmartClass Pro: {"https" if secure else "http"}://{args.host}:{args.port}', flush=True)
    return server


if __name__ == "__main__":
    create_server().serve_forever()
