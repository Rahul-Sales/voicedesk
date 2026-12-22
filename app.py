import json, tempfile, secrets, webbrowser, threading, shutil, subprocess
from pathlib import Path
from http.server import ThreadingHTTPServer,BaseHTTPRequestHandler
import audio_engine as ae
token='/'+secrets.token_urlsafe(24)+'/'
state={'busy':False};lock=threading.Lock()
def status(t):state['status']=t
def work(path,s):
    try:
        if path=='transcribe':res=ae.transcript(folder,status)
        elif path=='revoice':res=ae.revoice(folder,s,status)
        else:
            res=ae.polish(folder,s['depth'],status)
            if s.get('video'):
                status('Attaching polished voice to video')
                try:
                    ae.run('-i',folder/'source','-i',folder/'voice.wav','-map','0:v:0','-map','1:a:0','-c:v','copy','-c:a','aac','-b:a','160k','-movflags','+faststart',folder/'voice.mp4')
                    res['video']=True
                except ValueError:res['notice']+=' Video could not be copied into MP4. Audio is ready.'
        state.update(result=res,status='Ready')
    except Exception as e:state.update(error=str(e) or type(e).__name__)
    finally:state['busy']=False
class Handler(BaseHTTPRequestHandler):
    def log_message(self,*args):pass
    def reply(self,v,code=200,typ='application/json'):
        if not isinstance(v,bytes):v=json.dumps(v).encode()
        self.send_response(code);self.send_header('Cache-Control','no-store');self.send_header('Content-Type',typ)
        self.send_header('Referrer-Policy','no-referrer');self.send_header('Content-Length',str(len(v)));self.end_headers();self.wfile.write(v)
    def do_GET(self):
        if not self.path.startswith(token):return self.reply({},404)
        name=self.path[len(token):].split('?')[0]
        if not name:return self.reply(Path(__file__).with_name('index.html').read_bytes(),typ='text/html; charset=utf-8')
        if name=='status':return self.reply(state.copy())
        if name not in ('voice.wav','voice.mp3','original.wav','voice.mp4') or not (folder/name).is_file():return self.reply({},404)
        typ={'.mp3':'audio/mpeg','.wav':'audio/wav','.mp4':'video/mp4'}[Path(name).suffix]
        with (folder/name).open('rb') as f:
            self.send_response(200);self.send_header('Content-Type',typ);self.send_header('Content-Length',str((folder/name).stat().st_size))
            self.send_header('Cache-Control','no-store');self.send_header('Content-Disposition','attachment; filename="VoiceDesk-'+name+'"');self.end_headers();shutil.copyfileobj(f,self.wfile)
    def do_POST(self):
        if not self.path.startswith(token) or self.headers.get('X-VoiceDesk')!='1':return self.reply({},403)
        path=self.path[len(token):]
        with lock:
            if state['busy']:return self.reply({'error':'A task is already running.'},409)
            try:
                n=int(self.headers['Content-Length'])
                if path=='source':
                    if not 0<n<=2*1024**3:raise ValueError('Choose a file under 2 GB.')
                    with (folder/'source').open('wb') as f:
                        while n:
                            data=self.rfile.read(min(n,1024*1024))
                            if not data:raise ValueError('Transfer interrupted')
                            f.write(data);n-=len(data)
                    return self.reply({'seconds':ae.prepare(folder)})
                if path not in ('polish','revoice','transcribe') or n>65000:raise ValueError('Check script length.')
                body=json.loads(self.rfile.read(n))
                state.clear();state.update(status='Starting…',busy=True)
                threading.Thread(target=work,args=(path,body),daemon=True).start()
                self.reply({})
            except Exception as e:self.reply({'error':str(e)},400)
if __name__=='__main__':
    with tempfile.TemporaryDirectory(ignore_cleanup_errors=True) as tmp,ThreadingHTTPServer(('127.0.0.1',0),Handler) as srv:
        folder=Path(tmp)
        url='http://127.0.0.1:'+str(srv.server_port)+token
        print('VoiceDesk - Keep this window open. Press Ctrl+C here after saving.\n'+url,flush=True)
        webbrowser.open(url)
        try:srv.serve_forever()
        except KeyboardInterrupt:pass
