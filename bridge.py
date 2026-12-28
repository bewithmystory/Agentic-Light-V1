"""Agentic Light V1: a private local status service; no cloud traffic."""
import argparse, hashlib, hmac, json, threading, time
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer
from pathlib import Path
ROOT=Path(__file__).resolve().parent
STATE=ROOT/'.local'
CONFIG=STATE/'config.json'
STATES={'idle':'O','working':'Y','waiting':'B','done':'G','error':'R'}
RANK={'idle':0,'done':1,'working':2,'waiting':3,'error':4}
TTL={'working':900,'waiting':1800,'done':600,'error':1800}
class Monitor:
    def __init__(self):
        self.events={};self.lock=threading.Lock()
    def update(self,agent,session,state):
        with self.lock:
            if state=='idle': self.events.pop((agent,session),None)
            else: self.events[(agent,session)]=(state,time.monotonic())
    def snapshot(self):
        with self.lock:
            now=time.monotonic()
            self.events={k:v for k,v in self.events.items() if now-v[1]<TTL[v[0]]}
            overall=max((v[0] for v in self.events.values()),key=RANK.get,default='idle')
            return {'state':overall,'light':STATES[overall],'sessions':[{'agent':k[0],'session':k[1],'state':v[0]} for k,v in self.events.items()]}
class Nano:
    def __init__(self,cfg):
        self.cfg=cfg;self.handle=None;self.health='simulation' if cfg['dry_run'] else 'connecting'
    def connect(self):
        if self.cfg['dry_run']:return
        import serial
        from serial.tools import list_ports
        chosen=next((p for p in list_ports.comports() if p.device==self.cfg['port']),None)
        if not chosen or chosen.hwid!=self.cfg['hwid']:raise RuntimeError('Confirmed Nano identity unavailable; reconnect and reinstall/confirm port')
        self.handle=serial.Serial(chosen.device,115200,timeout=.3,write_timeout=.3)
        time.sleep(2)
        self.handle.reset_input_buffer()
        self.handle.write(b'?\n')
        line=self.handle.readline().decode(errors='replace').strip()
        if not (line.startswith('AGENTIC-LIGHT 1.0 ') or line.startswith('AGENTLIGHT 1.1-Nano ')):
            self.close(); raise RuntimeError('Nano handshake not recognized; no LED commands sent')
        self.health='connected'
    def send(self,c):
        if self.handle:
            try:
                self.handle.write((c+'\n').encode());self.handle.readline()
            except Exception:self.health='disconnected; stop and start after confirming port';self.close()
    def close(self):
        if self.handle:
            try:self.handle.close()
            except Exception:pass
            self.handle=None
def serve(cfg):
    monitor=Monitor(); device=Nano(cfg); stop=threading.Event()
    def work():
        try:device.connect()
        except Exception as exc:device.health=str(exc);device.close()
        last=None;sent=0
        while not stop.wait(.15):
            light=monitor.snapshot()['light']
            if last!=light or time.monotonic()-sent>20:
                device.send(light);last=light;sent=time.monotonic()
        device.send('O');device.close()
    class Handler(BaseHTTPRequestHandler):
        def log_message(self,*args):pass
        def reply(self,code,obj):
            body=json.dumps(obj).encode()
            self.send_response(code);self.send_header('Content-Type','application/json');self.send_header('Content-Length',str(len(body)));self.end_headers()
            try:self.wfile.write(body)
            except OSError:pass
        def authorized(self):
            return hmac.compare_digest(self.headers.get('Authorization',''),'Bearer '+cfg['token'])
        def do_GET(self):
            if not self.authorized():return self.reply(403,{})
            if self.path!='/status':return self.reply(404,{})
            self.reply(200,dict(monitor.snapshot(),device=device.health))
        def do_POST(self):
            if not self.authorized():return self.reply(403,{})
            if self.path=='/stop':
                self.reply(200,{'ok':True});stop.set();threading.Thread(target=server.shutdown,daemon=True).start();return
            if self.path!='/event':return self.reply(404,{})
            try:
                n=int(self.headers.get('Content-Length','0'))
                if not 0<n<=2048:raise ValueError()
                self.connection.settimeout(.5)
                data=json.loads(self.rfile.read(n))
                agent,session,state=(data[k] for k in ('agent','session','state'))
                if not isinstance(agent,str) or agent not in ('codex','claude','copilot','generic','test'):raise ValueError()
                if not isinstance(session,str) or not session.isalnum() or len(session)>64 or state not in STATES:raise ValueError()
                monitor.update(agent,session,state)
            except (ValueError,KeyError,TypeError,OSError):return self.reply(400,{})
            self.reply(200,{'ok':True})
    server=ThreadingHTTPServer(('127.0.0.1',cfg['http_port']),Handler)
    server.daemon_threads=True
    th=threading.Thread(target=work,daemon=True);th.start()
    try:server.serve_forever()
    finally:stop.set();th.join(4);server.server_close()
if __name__=='__main__':serve(json.loads(CONFIG.read_text()))
