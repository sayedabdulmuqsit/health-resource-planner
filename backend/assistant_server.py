"""Local server for planner.html plus the 'Ask the planner' AI assistant (Groq).
Run:  set GROQ_API_KEY first (never put the key in a file you commit), then  python backend/assistant_server.py
Open: http://localhost:8000/planner.html"""
import os,json,urllib.request
from http.server import SimpleHTTPRequestHandler,ThreadingHTTPServer
ROOT=os.path.dirname(os.path.dirname(os.path.abspath(__file__)));ENV=os.path.join(ROOT,'.env')
if os.path.exists(ENV):  # optional: lines like GROQ_API_KEY=your-key
    for ln in open(ENV,encoding='utf-8'):
        if '=' in ln and not ln.strip().startswith('#'):
            k,v=ln.strip().split('=',1);os.environ.setdefault(k.strip(),v.strip().strip('"\''))
BASE=os.environ.get('GROQ_BASE_URL','https://api.groq.com/openai/v1');MODEL=os.environ.get('GROQ_MODEL','openai/gpt-oss-120b')
ALLOWED={'/planner.html','/index.html','/sample_beds.csv','/sample_stock.csv'}
SYS=("You help hospital planners read a resource-planning summary. Use ONLY the numbers in the JSON provided. "
"If the answer is not in the numbers, say so. Do not give clinical advice or invent figures. Be brief: at most 5 short sentences or bullets, plain language.")
class H(SimpleHTTPRequestHandler):
    def __init__(self,*a,**k):super().__init__(*a,directory=ROOT,**k)
    def reply(self,code,obj):
        b=json.dumps(obj).encode();self.send_response(code);self.send_header('Content-Type','application/json');self.send_header('Content-Length',str(len(b)));self.end_headers();self.wfile.write(b)
    def do_GET(self):
        p=self.path.split('?')[0]
        if p=='/':self.path='/planner.html'
        elif p not in ALLOWED:return self.send_error(404)
        f=self.path.split('?')[0]
        self.path=('/data/samples' if f.endswith('.csv') else '/docs')+f
        return super().do_GET()
    def do_POST(self):
        if self.path!='/ask':return self.send_error(404)
        try:
            n=int(self.headers.get('Content-Length',0));d=json.loads(self.rfile.read(min(n,200000)))
            q=str(d.get('question',''))[:500];ctx=json.dumps(d.get('context',{}))[:12000];key=os.environ.get('GROQ_API_KEY')
            if not q.strip():return self.reply(400,{'error':'Please type a question.'})
            if not key:return self.reply(500,{'error':'GROQ_API_KEY is not set on the server.'})
            body=json.dumps({'model':MODEL,'temperature':0.2,'max_completion_tokens':1024,'reasoning_effort':'low','messages':[{'role':'system','content':SYS},{'role':'user','content':'Planner numbers (JSON):\n'+ctx+'\n\nQuestion: '+q}]}).encode()
            req=urllib.request.Request(BASE+'/chat/completions',body,{'Content-Type':'application/json','Authorization':'Bearer '+key})
            with urllib.request.urlopen(req,timeout=30) as r:out=json.load(r)
            self.reply(200,{'answer':out['choices'][0]['message']['content']})
        except Exception as e:self.reply(502,{'error':'Assistant request failed: '+type(e).__name__+' '+str(e)[:120]})
if __name__=='__main__':
    port=int(os.environ.get('PORT',8000));print('Open http://localhost:%d/planner.html'%port);ThreadingHTTPServer(('127.0.0.1',port),H).serve_forever()