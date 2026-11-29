"""Run: python test_assistant.py   (uses a fake Groq server, no key or internet needed)"""
import os,json,threading,urllib.request,urllib.error,sys
from http.server import BaseHTTPRequestHandler,ThreadingHTTPServer
seen={}
class G(BaseHTTPRequestHandler):
    def do_POST(self):
        seen['auth']=self.headers.get('Authorization');seen['path']=self.path;seen['body']=json.loads(self.rfile.read(int(self.headers['Content-Length'])))
        b=json.dumps({'choices':[{'message':{'content':'Move saline from Ward A to Ward B.'}}]}).encode();self.send_response(200);self.send_header('Content-Type','application/json');self.end_headers();self.wfile.write(b)
    def log_message(self,*a):pass
g=ThreadingHTTPServer(('127.0.0.1',0),G);threading.Thread(target=g.serve_forever,daemon=True).start()
os.environ['GROQ_BASE_URL']='http://127.0.0.1:%d'%g.server_port;os.environ.pop('GROQ_API_KEY',None)
sys.path.insert(0,os.path.dirname(os.path.abspath(__file__))+'/../backend');import assistant_server as A
s=ThreadingHTTPServer(('127.0.0.1',0),A.H);threading.Thread(target=s.serve_forever,daemon=True).start();U='http://127.0.0.1:%d'%s.server_port
fails=0
def t(n,c):
    global fails;print(('PASS  ' if c else 'FAIL  ')+n);fails+=0 if c else 1
def post(d):
    r=urllib.request.Request(U+'/ask',json.dumps(d).encode(),{'Content-Type':'application/json'})
    try:
        with urllib.request.urlopen(r) as x:return x.status,json.load(x)
    except urllib.error.HTTPError as e:return e.code,json.load(e)
def get(p):
    try:
        with urllib.request.urlopen(U+p) as x:return x.status
    except urllib.error.HTTPError as e:return e.code
t('no key set: clear error, no crash',post({'question':'hi','context':{}})[0]==500)
os.environ['GROQ_API_KEY']='gsk_test123'
c,j=post({'question':'What should we move?','context':{'supplies':{'items_expiring':3}}})
t('with key: answer returned',c==200 and 'Ward B' in j['answer'])
t('key sent to Groq as a bearer token, to the chat endpoint',seen['auth']=='Bearer gsk_test123' and seen['path']=='/chat/completions')
t('only the planner numbers and question are sent',seen['body']['messages'][1]['content'].count('items_expiring')==1 and 'What should we move?' in seen['body']['messages'][1]['content'])
t('system prompt restricts to the given numbers',seen['body']['messages'][0]['role']=='system' and 'ONLY the numbers' in seen['body']['messages'][0]['content'])
t('empty question rejected',post({'question':'  ','context':{}})[0]==400)
t('key never appears in any response',all('gsk_test123' not in json.dumps(post({'question':q,'context':{}})[1]) for q in['x','key?']))
t('planner page is served',get('/planner.html')==200 and get('/')==200)
t('other files (.env, server code) are not served',get('/.env')==404 and get('/assistant_server.py')==404)
sys.exit(1 if fails else 0)
