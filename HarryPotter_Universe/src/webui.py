import json, os, secrets, threading, webbrowser
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer
from openai import OpenAI, AuthenticationError, RateLimitError, PermissionDeniedError
from .db import ROOT, statements
from .chatbot import Chatbot, GPT
from .server import ephemeral
from .verify import verify
from .turkish import EXAMPLES as TR
from .french import EXAMPLES as FR, ALIASES
from .evaluate import new_run
from openai import APITimeoutError

state={'status':'idle','results':[]}
stop=threading.Event()

def session(key):
    return OpenAI(api_key=key,base_url='https://api.openai.com/v1',timeout=900,max_retries=0)

def report(folder, mode, record):
    state.update(folder=folder.name,results=state['results']+[dict(record,mode=mode)])

def failure(exc):
    if isinstance(exc,AuthenticationError): return 'auth'
    if isinstance(exc,PermissionDeniedError): return 'access'
    if isinstance(exc,RateLimitError): return 'quota'
    if isinstance(exc,APITimeoutError): return 'timeout'
    return 'failed'

def evaluate(key, language):
    try:
        with session(key) as client:
            folder=new_run(driver,model=GPT(client),progress=report,stop=stop,language=language)
            state.update(folder=folder.name,status='done' if len(state['results'])==30 else 'stopped')
    except Exception as exc:
        state.update(status='error',error=failure(exc))
    finally:
        gate.release()


items=json.loads((ROOT/'data/testset.json').read_text())
locales={'tr':TR, 'fr':FR, 'en':[(x['question'], x['gold_answer']) for x in items]}
model=os.getenv('OPENAI_MODEL') or 'gpt-6-luna'
token=secrets.token_urlsafe()
gate=threading.Lock()

class Handler(BaseHTTPRequestHandler):
    def log_message(self,*args): pass

    def reply(self,value,status=200,mime='application/json'):
        body=value if isinstance(value,bytes) else json.dumps(value).encode()
        self.send_response(status)
        self.send_header('Content-Type',mime+'; charset=utf-8')
        self.send_header('Content-Length',str(len(body)))
        self.send_header('Cache-Control','no-store')
        self.send_header('Content-Security-Policy',"default-src 'self'; frame-ancestors 'none'; base-uri 'none'; form-action 'none'")
        self.end_headers()
        self.wfile.write(body)

    def do_GET(self):
        if self.headers.get('Host')!=host: return self.reply({},403)
        if self.path=='/config':
            return self.reply(dict(model=model,token=token,locales=locales,ids=[x['id'] for x in items],
                                   french_names={en:fr for fr,en in ALIASES.items()},labels=[x['gold_provenance'] for x in items]))
        mime={'/i18n.js':'text/javascript','/dagre.min.js':'text/javascript','/graph.js':'text/javascript','/':'text/html','/app.js':'text/javascript','/style.css':'text/css','/castle.svg':'image/svg+xml'}
        if self.path not in mime: return self.reply({},404)
        self.reply((ROOT/'ui'/(self.path[1:] or 'index.html')).read_bytes(),mime=mime[self.path])

    def do_POST(self):
        if (self.headers.get('Host')!=host or self.headers.get('Origin')!='http://'+host
            or self.headers.get('X-Session')!=token or self.path not in ('/ask','/evaluate','/progress','/stop')):
            return self.reply({},403)
        if self.path=='/progress': return self.reply(state.copy())
        if self.path=='/stop':
            stop.set()
            return self.reply({'ok':True})
        worker=False
        if not gate.acquire(False): return self.reply({'error':'busy'},409)
        try:
            n=int(self.headers['Content-Length'])
            if not 0<n<16000: raise ValueError
            data=json.loads(self.rfile.read(n))
            lang=data.get('lang','en')
            if lang not in locales: raise ValueError
            if self.path=='/ask' and 'example' in data:
                i=data['example']
                if type(i)!=int or not 0<=i<len(items): raise ValueError
                x=items[i]
                rows=reference.run_query(x['gold_cypher'],x['question'])
                return self.reply(dict(question=locales[lang][i][0],answer=locales[lang][i][1],lang=lang,cypher=x['gold_cypher'],
                    label=x['gold_provenance'],rows=rows,example=x['id']))
            key=data['key'].strip()
            if not key.startswith('sk-') or not key.isascii() or not key.isprintable(): raise ValueError
            if self.path=='/evaluate':
                if data.get('confirm')!=30: raise ValueError
                stop.clear()
                state.update(status='running',results=[],error='',folder='',lang=lang)
                threading.Thread(target=evaluate,args=(key,lang),daemon=True).start()
                worker=True
                return self.reply({'ok':True})
            q=data['question'].strip()
            if not q or len(q)>1200: raise ValueError
            with session(key) as client:
                bot=Chatbot(driver,GPT(client))
                modes=[False,True] if data.get('compare') is True else [data.get('pruning') is True]
                results=[]
                for mode in modes:
                    try: results.append(bot.ask(q,pruning=mode,language=lang))
                    except Exception as exc:
                        if not results: raise
                        return self.reply(dict(results=results,warning=failure(exc)))
            self.reply(dict(results=results))
        except (ValueError,KeyError,TypeError,AttributeError): self.reply({'error':'invalid'},400)
        except Exception as exc: self.reply({'error':failure(exc)},401 if isinstance(exc,AuthenticationError) else 502)
        finally:
            if not worker: gate.release()

if __name__=='__main__':
    with ephemeral() as driver:
        with driver.session(database='neo4j') as s:
            for stmt in statements('export')[:1]+statements('indexes')+['CALL db.awaitIndexes(300)']:
                s.run(stmt).consume()
        verify(driver,save=False)
        reference=Chatbot(driver,llm=object())
        with ThreadingHTTPServer(('127.0.0.1',0),Handler) as http:
            host='127.0.0.1:'+str(http.server_port)
            print('http://'+host,'   Durdurmak için Ctrl+C',flush=True)
            if not os.getenv('NO_BROWSER'): webbrowser.open('http://'+host)
            try: http.serve_forever()
            except KeyboardInterrupt: pass
