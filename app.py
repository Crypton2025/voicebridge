from http.server import ThreadingHTTPServer, BaseHTTPRequestHandler
from urllib.parse import urlsplit, parse_qs
from pathlib import Path
import json, secrets, threading, time, re, argparse, ssl
ROOT=Path(__file__).resolve().parent
LANGS={'ru':'he','he':'ru'}
MAX_CHARS=1000
class Translator:
    def __init__(self): self.loaded={}; self.lock=threading.Lock()
    def translate(self,lang,text):
        import torch
        from transformers import MarianMTModel, MarianTokenizer
        pair=f'{lang}-{LANGS[lang]}'
        with self.lock:
            if pair not in self.loaded:
                torch.set_num_threads(2)
                path=ROOT/'models'/pair
                if not (path/'pytorch_model.bin').is_file(): raise RuntimeError('Сначала установите модели.')
                tok=MarianTokenizer.from_pretrained(path, local_files_only=True)
                mod=MarianMTModel.from_pretrained(path, local_files_only=True, weights_only=True).eval()
                self.loaded[pair]=(tok,mod)
            tok,mod=self.loaded[pair]
            with torch.inference_mode():
                return tok.decode(mod.generate(**tok([text],return_tensors='pt',truncation=True,max_length=480),max_new_tokens=220,num_beams=2)[0],skip_special_tokens=True)
class Rooms:
    def __init__(self):self.rooms={};self.lock=threading.RLock()
    def cleanup(self):
        cutoff=time.monotonic()-3600
        for key in list(self.rooms):
            if self.rooms[key]['last']<cutoff:del self.rooms[key]
    def create(self):
        with self.lock:
            self.cleanup()
            if len(self.rooms)>=100:raise ValueError('Нет свободных комнат.')
            rid=secrets.token_urlsafe(16); tokens={k:secrets.token_urlsafe(24) for k in LANGS}
            self.rooms[rid]={'tokens':tokens,'messages':[],'drafts':{},'seq':0,'last':time.monotonic()}
            return {'room':rid,'tokens':tokens}
    def auth(self,rid,token):
        self.cleanup();r=self.rooms.get(rid)
        if r:
            for lang,v in r['tokens'].items():
                if secrets.compare_digest(v,token):r['last']=time.monotonic();return r,lang
        raise PermissionError('Неверное приглашение или комната истекла.')
    def prepare(self,rid,token,text,translator):
        with self.lock:r,l=self.auth(rid,token)
        if not isinstance(text,str) or not text.strip() or len(text)>MAX_CHARS:raise ValueError('Введите от 1 до 1000 символов.')
        text=text.strip();start=time.perf_counter();translated=translator.translate(l,text);elapsed=round(time.perf_counter()-start,3)
        if not translated.strip():raise RuntimeError('Модель вернула пустой перевод.')
        back=translator.translate(LANGS[l],translated)
        warning=re.findall(r'\d+(?:[.,:]\d+)*',text)!=re.findall(r'\d+(?:[.,:]\d+)*',translated)
        draft={'id':secrets.token_urlsafe(12),'from':l,'to':LANGS[l],'source':text,'translation':translated,'number_warning':warning,'back_translation':back,'model_seconds':elapsed}
        with self.lock:r,_=self.auth(rid,token);r['drafts'][l]=draft
        return draft
    def send(self,rid,token,did,confirmed):
        with self.lock:
            r,l=self.auth(rid,token);d=r['drafts'].get(l)
            if not d or d['id']!=did:raise ValueError('Черновик истёк или уже отправлен.')
            if d['number_warning'] and confirmed is not True:raise ValueError('Нужно подтвердить цифры.')
            r['seq']+=1;m={**d,'seq':r['seq']};r['messages'].append(m);r['messages']=r['messages'][-50:];del r['drafts'][l];return m
    def poll(self,rid,token,after):
        with self.lock:
            r,l=self.auth(rid,token);return {'messages':[m for m in r['messages'] if m['seq']>after],'lang':l}
    def close(self,rid,token):
        with self.lock:self.auth(rid,token);del self.rooms[rid]
class AppHandler(BaseHTTPRequestHandler):
    def log_message(self,*args):pass
    def respond(self,status,obj):
        data=json.dumps(obj,ensure_ascii=False).encode();self.send_response(status);self.headers_out('application/json; charset=utf-8',len(data));self.end_headers();self.wfile.write(data)
    def headers_out(self,ctype,n):
        self.send_header('Content-Type',ctype);self.send_header('Content-Length',str(n));self.send_header('Cache-Control','no-store');self.send_header('Referrer-Policy','no-referrer');self.send_header('X-Content-Type-Options','nosniff');self.send_header('Content-Security-Policy',"default-src 'self'; script-src 'self'; style-src 'self'; connect-src 'self'; frame-ancestors 'none'; base-uri 'none'")
    def do_GET(self):
        file={'/':'index.html','/app.js':'app.js','/style.css':'style.css'}.get(urlsplit(self.path).path)
        if not file:return self.respond(404,{'error':'Not found'})
        data=(ROOT/'web'/file).read_bytes();self.send_response(200);self.headers_out({'index.html':'text/html; charset=utf-8','app.js':'application/javascript; charset=utf-8','style.css':'text/css; charset=utf-8'}[file],len(data));self.end_headers();self.wfile.write(data)
    def do_POST(self):
        try:
            if self.headers.get('Origin') and self.headers['Origin'] not in self.server.origins:raise PermissionError('Неверный origin.')
            n=int(self.headers.get('Content-Length','0'))
            if not 0<n<=8192:raise ValueError('Некорректный размер.')
            b=json.loads(self.rfile.read(n));path=urlsplit(self.path).path
            if path=='/api/create':result=self.server.rooms.create()
            else:
                rid,token=b['room'],b['token']
                if not isinstance(rid,str) or not isinstance(token,str):raise ValueError('Неверный формат.')
                if path=='/api/prepare':result=self.server.rooms.prepare(rid,token,b['text'],self.server.translator)
                elif path=='/api/send':result=self.server.rooms.send(rid,token,b['id'],b.get('confirmed'))
                elif path=='/api/poll':result=self.server.rooms.poll(rid,token,int(b.get('after',0)))
                elif path=='/api/close':self.server.rooms.close(rid,token);result={'closed':True}
                else:return self.respond(404,{'error':'Not found'})
            self.respond(200,result)
        except PermissionError as e:self.respond(403,{'error':str(e)})
        except (ValueError,KeyError,TypeError) as e:self.respond(400,{'error':str(e)})
        except Exception as e:print(type(e).__name__,flush=True);self.respond(503,{'error':'Перевод недоступен. Проверьте модели и сервер.'})
def make_server(host='127.0.0.1',port=8765,translator=None,origin=None):
    s=ThreadingHTTPServer((host,port),AppHandler);s.rooms=Rooms();s.translator=translator or Translator();s.origins={f'http://localhost:{s.server_port}',f'http://127.0.0.1:{s.server_port}'}
    if origin:s.origins.add(origin)
    return s
if __name__=='__main__':
    p=argparse.ArgumentParser();p.add_argument('--port',type=int,default=8765);p.add_argument('--host',default='127.0.0.1');p.add_argument('--origin');p.add_argument('--cert');p.add_argument('--key');a=p.parse_args()
    if a.host!='127.0.0.1' and not (a.cert and a.key and a.origin and a.origin.startswith('https://')):p.error('Для других устройств обязателен HTTPS и --origin.')
    s=make_server(a.host,a.port,origin=a.origin)
    if a.cert and a.key:
        ctx=ssl.SSLContext(ssl.PROTOCOL_TLS_SERVER);ctx.load_cert_chain(a.cert,a.key);s.socket=ctx.wrap_socket(s.socket,server_side=True)
    print('VoiceBridge running at',a.origin or f'http://127.0.0.1:{a.port}',flush=True);s.serve_forever()
