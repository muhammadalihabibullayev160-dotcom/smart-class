import base64, subprocess, sys, tempfile, shutil, time, urllib.request, urllib.error, http.cookiejar, json
from pathlib import Path

with tempfile.TemporaryDirectory() as folder:
    for name in ('server.py','index.html'):
        shutil.copy(Path(__file__).with_name(name),folder)
    p = subprocess.Popen([sys.executable,'-u','server.py','--port','18765'],cwd=folder,stdin=subprocess.PIPE,stdout=subprocess.PIPE,stderr=subprocess.DEVNULL,text=True)
    try:
        p.stdin.write('TestClassPass2026!\n'); p.stdin.flush()
        code = p.stdout.readline().strip().split(': ',1)[1]
        p.stdout.readline()
        def client():
            return urllib.request.build_opener(urllib.request.HTTPCookieProcessor(http.cookiejar.CookieJar()))
        def req(c,path,payload=None,expected=200):
            r = urllib.request.Request('http://127.0.0.1:18765'+path, data=None if payload is None else json.dumps(payload).encode(),headers={'Content-Type':'application/json'})
            try:
                with c.open(r,timeout=3) as f:
                    assert f.status==expected
                    return json.load(f)
            except urllib.error.HTTPError as e:
                assert e.code==expected,(e.code,expected)
        teacher,student,visitor=client(),client(),client()
        req(visitor,'/state',expected=401)
        req(visitor,'/login',{'role':'teacher','password':'bad'},403)
        req(teacher,'/login',{'role':'teacher','password':'TestClassPass2026!'})
        req(student,'/login',{'role':'student','code':code,'name':'Test learner'})
        assert not req(student,'/state')['student']['approved']
        req(student,'/send',{'target':'all','content':'bad','kind':'message'},403)
        req(teacher,'/group',{'name':'9-B'})
        ident=req(teacher,'/state')['students'][0]['id']
        req(teacher,'/approve',{'id':ident,'group':'9-B'})
        req(teacher,'/send',{'target':'group:9-B','content':'Test assignment','kind':'task'})
        assert req(student,'/state')['messages'][0]['content']=='Test assignment'
        req(teacher,'/send',{'target':'all','content':'javascript:alert(1)','kind':'link'},400)
        assert len(req(teacher,'/state')['history'])==4
        encoded=base64.b64encode(b'Classroom worksheet').decode('ascii')
        req(teacher,'/send',{'target':ident,'kind':'attachment','filename':'worksheet.txt','content':encoded})
        received=req(student,'/state')['messages'][-1]
        assert received['filename']=='worksheet.txt' and base64.b64decode(received['content'])==b'Classroom worksheet'
        print('PASS: classroom document transfer')
        req(student,'/leave-request',{})
        assert req(teacher,'/state')['students'][0]['leave']=='pending'
        req(student,'/leave-response',{'id':ident,'decision':'approved'},403)
        req(teacher,'/leave-response',{'id':ident,'decision':'approved'})
        assert req(student,'/state')['student']['leave']=='approved'
        print('PASS: voluntary leave requests')
        assert (Path(folder)/'classroom.json').exists()
        print('PASS: login, roles, approval, groups, messaging, link validation, history')
    finally:
        p.terminate();p.wait(timeout=5)
