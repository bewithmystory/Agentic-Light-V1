"""Review-first project-local setup and control, Windows/macOS/Linux test support."""
import argparse,json,os,sys,pathlib,subprocess,venv,time,secrets,socket,re,shutil
from hooks import MAP,request
ROOT=pathlib.Path(__file__).resolve().parent
LOCAL=ROOT/'.local'; CONFIG=LOCAL/'config.json'; MANIFEST=LOCAL/'manifest.json'
ENV=ROOT/'.venv'; PY=ENV/('Scripts/python.exe' if os.name=='nt' else 'bin/python')
def ask(text):return input(text+' [y/N] ').strip().lower()=='y'
def read(path):
    def unique(pairs):
        d=dict(pairs)
        if len(d)!=len(pairs):raise ValueError('Duplicate JSON keys; review manually')
        return d
    if path.is_symlink():raise ValueError('Symlink refused: '+str(path))
    if not path.exists():return {}
    obj=json.loads(path.read_text(encoding='utf-8-sig'),object_pairs_hook=unique)
    if not isinstance(obj,dict):raise ValueError('Expected JSON object: '+str(path))
    return obj
def write(path,obj,backup=False):
    path.parent.mkdir(parents=True,exist_ok=True)
    if path.is_symlink():raise ValueError('Symlink refused')
    if backup and path.exists():shutil.copy2(path,path.with_name(path.name+'.'+str(time.time_ns())+'.bak'))
    temp=path.with_name(path.name+'.'+str(time.time_ns())+'.tmp')
    fd=os.open(temp,os.O_WRONLY|os.O_CREAT|os.O_EXCL,0o600)
    with os.fdopen(fd,'w',encoding='utf-8') as f:json.dump(obj,f,indent=2);f.write('\n')
    os.replace(temp,path)
def agent_targets():
    h=pathlib.Path.home()
    return {'codex':pathlib.Path(os.getenv('CODEX_HOME',str(h/'.codex')))/'hooks.json',
    'claude':pathlib.Path(os.getenv('CLAUDE_CONFIG_DIR',str(h/'.claude')))/'settings.json',
    'copilot':pathlib.Path(os.getenv('COPILOT_HOME',str(h/'.copilot')))/'hooks'/'agentic-light-v1.json'}
def safe_quote(path):
    # Forward-slash absolute paths, shell double quotes. Reject shell expansion characters.
    s=path.as_posix()
    if any(c in s for c in '"\n\r$%&`!|<>;'):raise ValueError('Unsupported shell punctuation in project path')
    return '"'+s+'"'
def template(agent):
    cmd=safe_quote(PY)+' -I '+safe_quote(ROOT/'hooks.py')
    events=list(MAP[agent])
    if agent=='codex':events.append('PostModelRequest')
    if agent=='copilot':
        # Explicit Bash and PowerShell forms also support VS Code Copilot harness.
        return {'version':1,'hooks':{e:[{'type':'command','bash':cmd+' '+agent+' '+e,'powershell':'& '+cmd+' '+agent+' '+e,'timeoutSec':3}] for e in events}}
    # Do not modify existing agent settings; append own distinct hook groups.
    def entry(e):
        out={'type':'command','command':cmd+' '+agent+' '+e,'timeout':3}
        if agent=='codex':out['commandWindows']='& '+cmd+' '+agent+' '+e
        return out
    return {'hooks':{e:[{'hooks':[entry(e)]}] for e in events}}
def modify(doc,tpl,remove=False):
    hooks=doc.setdefault('hooks',{})
    if not isinstance(hooks,dict):raise ValueError('Invalid hooks object')
    for event,entries in tpl['hooks'].items():
        current=hooks.get(event,[])
        if not isinstance(current,list):raise ValueError('Invalid event hook list')
        for item in entries:
            if remove and item in current:current.remove(item)
            elif not remove and item not in current:current.append(item)
        if current:hooks[event]=current
        elif event in hooks:del hooks[event]
    return doc
def plan(agents):
    changes=[]
    for agent in agents:
        path=agent_targets()[agent]; existed=path.exists(); old=read(path); tpl=template(agent)
        if agent=='copilot':
            if existed and old!=tpl:raise ValueError('Named Copilot config collision; refusing overwrite')
            new=tpl
        else:new=modify(json.loads(json.dumps(old)),tpl)
        changes.append((agent,path,old,new,existed,tpl))
    return changes
def ports():
    # list metadata only, no opening any port.
    code='from serial.tools import list_ports; import json; print(json.dumps([{"device":p.device,"description":p.description,"hwid":p.hwid} for p in list_ports.comports()]))'
    return json.loads(subprocess.check_output([str(PY),'-c',code],text=True))
def choose_port(explicit):
    available=ports()
    for p in available:print(p['device'],p['description'])
    port=explicit or input('Type the dedicated Nano USB port exactly (disconnect all other boards, including CNC Uno): ').strip()
    selected=next((x for x in available if x['device']==port),None)
    if not selected:raise ValueError('Selected port not listed')
    if not ask('Confirm this is the dedicated, pre-flashed Nano; no other boards connected and no serial monitor open?'):raise ValueError('Port not confirmed')
    return selected
def start():
    cfg=read(CONFIG)
    if not cfg:raise ValueError('Install first')
    try:
        request('/status')
        print('Already running');return
    except Exception:pass
    if not cfg['dry_run'] and not ask('Confirm only dedicated Nano '+cfg['port']+' connected, and serial monitor closed?'):return
    flags=(subprocess.CREATE_NEW_PROCESS_GROUP|subprocess.DETACHED_PROCESS) if os.name=='nt' else 0
    with (LOCAL/'daemon.log').open('a') as out:
        subprocess.Popen([str(PY),str(ROOT/'bridge.py')],cwd=ROOT,stdin=subprocess.DEVNULL,stdout=out,stderr=out,creationflags=flags,start_new_session=os.name!='nt')
    for _ in range(80):
        try:
            result=request('/status',timeout=.2)
            if result['device']=='connecting':time.sleep(.1);continue
            print(json.dumps(result,indent=2));return
        except Exception:time.sleep(.1)
    raise ValueError('Daemon did not start; check .local/daemon.log (no hook content)')
def stop():
    try:request('/stop',{});print('Stop requested')
    except Exception:print('Not running or not reachable')
def install(args):
    if CONFIG.exists() or MANIFEST.exists():raise ValueError('Already installed; uninstall before a fresh install, or use start')
    changes=plan(args.agents)
    print('Proposed local installation: Python virtual environment in this repository, pyserial 3.5 if hardware, private background service and:')
    for agent,path,old,new,existed,tpl in changes: print(agent,path,json.dumps(tpl,indent=2))
    print('No firmware flash, no admin privileges, no policy changes; restart agents and review their normal hook approvals.')
    if not ask('Approve these local changes?'):return
    if not PY.exists():venv.EnvBuilder(with_pip=True).create(ENV)
    if args.dry_run:p={'device':None,'hwid':None}
    else:
        subprocess.run([str(PY),'-m','pip','install','-r',str(ROOT/'requirements.txt')],check=True)
        p=choose_port(args.port)
    with socket.socket() as s:
        s.bind(('127.0.0.1',0));http_port=s.getsockname()[1]
    cfg={'http_port':http_port,'token':secrets.token_urlsafe(32),'port':p['device'],'hwid':p['hwid'],'dry_run':args.dry_run}
    manifest=[]
    write(CONFIG,cfg)
    try:
        for agent,path,old,new,existed,tpl in changes:
            # If settings changed while reviewing, do not overwrite.
            if path.exists()!=existed or read(path)!=old:raise ValueError('Hook settings changed since preview; retry after uninstall')
            if new!=old:
                write(path,new,backup=True)
                manifest.append({'agent':agent,'path':str(path),'template':tpl,'created':not existed,'old':{'hooks':{event:[x for x in values if x in tpl['hooks'].get(event,[])] for event,values in old.get('hooks',{}).items() if event in tpl['hooks']}}})
                write(MANIFEST,manifest)
        write(MANIFEST,manifest)
    except Exception:
        print('Installation partly applied; run uninstall to remove exactly added hooks.');raise
    # Port was confirmed in this installation. Start still asks explicitly before hardware access.
    start()
def uninstall():
    if not CONFIG.exists() and not MANIFEST.exists():print('Nothing to uninstall');return
    entries=json.loads(MANIFEST.read_text()) if MANIFEST.exists() else []
    print('Remove exact entries added by this installer; preserve unrelated and later settings.')
    for row in entries:print(row['path'])
    if not ask('Proceed?'):return
    stop()
    for row in entries:
        path=pathlib.Path(row['path']);obj=read(path)
        if not path.exists():continue
        if row['agent']=='copilot':
            if obj!=row['template']:raise ValueError('Copilot file edited; remove own hook manually, then retry')
            path.rename(path.with_name(path.name+'.'+str(time.time_ns())+'.bak'))
        else:
            # Remove only appended entries, except exact pre-existing entries.
            tpl=json.loads(json.dumps(row['template']))
            for event in list(tpl['hooks']):
                tpl['hooks'][event]=[x for x in tpl['hooks'][event] if x not in row['old'].get('hooks',{}).get(event,[])]
            new=modify(obj,tpl,True)
            if not row['old'].get('hooks') and not new.get('hooks'):new.pop('hooks',None)
            if row['created'] and not new:path.rename(path.with_name(path.name+'.'+str(time.time_ns())+'.bak'))
            else:write(path,new,backup=True)
    MANIFEST.unlink(missing_ok=True);CONFIG.unlink(missing_ok=True)
    print('Hooks removed. The virtual environment and code remain; backups retained. Restart agents.')
def diagnostic():
    for state in ('working','waiting','done','error','idle'):
        request('/event',{'agent':'test','session':'sanity','state':state});print(state,request('/status')['light']);time.sleep(.7)
def main():
    p=argparse.ArgumentParser()
    p.add_argument('command',choices=['install','start','stop','status','test','uninstall','event'],nargs='?',default='install')
    p.add_argument('--port');p.add_argument('--agents',choices=['codex','claude','copilot'],nargs='+',default=['codex','claude','copilot'])
    p.add_argument('--dry-run',action='store_true');p.add_argument('--session',default='adapter');p.add_argument('--state',choices=['idle','working','waiting','done','error'])
    a=p.parse_args()
    try:
        if a.command=='install':install(a)
        elif a.command=='start':start()
        elif a.command=='stop':stop()
        elif a.command=='status':print(json.dumps(request('/status'),indent=2))
        elif a.command=='test':diagnostic()
        elif a.command=='uninstall':uninstall()
        elif a.command=='event':
            if not a.state:raise ValueError('--state required')
            import hashlib
            request('/event',{'agent':'generic','session':hashlib.sha256(a.session.encode()).hexdigest()[:24],'state':a.state})
    except (ValueError,OSError,subprocess.CalledProcessError) as exc:print('Setup/control error:',exc,file=sys.stderr);return 1
    return 0
if __name__=='__main__':sys.exit(main())
