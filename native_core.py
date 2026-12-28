"""User-level packaged app backend. No Python or shell dependency on target PC."""
import json, os, pathlib, sys, subprocess, socket, secrets, time, shutil, shlex
import bridge, hooks
from install import read, write, modify, agent_targets
P=pathlib.Path
_child=None
def data_dir():
    if sys.platform=='win32':return P(os.environ['LOCALAPPDATA'])/'Agentic Light V1'/'data'
    if sys.platform=='darwin':return P.home()/'Library'/'Application Support'/'Agentic Light V1'
    return P(os.environ.get('XDG_DATA_HOME',str(P.home()/'.local'/'share')))/'agentic-light-v1'
def setup_paths(data=None):
    global DATA,CONFIG,MANIFEST
    DATA=P(data) if data else data_dir()
    CONFIG=DATA/'config.json';MANIFEST=DATA/'manifest.json'
    bridge.CONFIG=CONFIG;hooks.CONFIG=CONFIG
setup_paths()
def runtime_args():
    if not getattr(sys,'frozen',False):return [sys.executable,str(P(__file__).with_name('native_runtime.py').resolve())]
    path=P(sys.executable).resolve()
    # GUI points at adjacent runtime on Windows or embedded runtime on macOS.
    if path.name.lower().startswith('agenticlightruntime'):return [str(path)]
    if sys.platform=='darwin':dest=path.parents[1]/'Resources'/'Runtime'/'AgenticLightRuntime'
    else:dest=path.parent/'Runtime'/'AgenticLightRuntime.exe'
    if not dest.is_file():raise ValueError('Packaged runtime missing. Reinstall from the official built package.')
    return [str(dest)]
def template(agent,args=None):
    seq=args or runtime_args()
    for a in seq:
        if any(c in a for c in '\r\n\x00'):raise ValueError('Unsupported path characters')
    # POSIX shells: shlex quoting; PowerShell: single quotes + doubled apostrophes.
    base=' '.join(shlex.quote(a.replace('\\','/')) for a in seq)
    ps='& '+' '.join("'"+a.replace("'","''")+"'" for a in seq)
    events=list(hooks.MAP[agent]) + (['PostModelRequest'] if agent=='codex' else [])
    if agent=='copilot':
        return {'version':1,'hooks':{e:[{'type':'command','bash':base+' hook '+agent+' '+e,'powershell':ps+' hook '+agent+' '+e,'timeoutSec':3}] for e in events}}
    def entry(e):
        # Claude supports direct exec via command + args. Avoid WSL/Git Bash path
        # confusion on Windows and preserve stdin exactly through the subprocess.
        if agent=='claude':
            return {'type':'command','command':seq[0],'args':seq[1:]+['hook',agent,e],'timeout':3}
        return {'type':'command','command':base+' hook '+agent+' '+e,'commandWindows':ps+' hook '+agent+' '+e,'timeout':3}
    return {'hooks':{e:[{'hooks':[entry(e)]}] for e in events}}
def old_install_conflict(obj,tpl):
    # Known old Agentic Light hook entry markers, not generic unrelated hooks.
    def visit(x):
        if isinstance(x,dict):
            for k,v in x.items():
                if k in ('command','commandWindows','bash','powershell','exec') and isinstance(v,str):
                    low=v.lower()
                    if any(tag in low for tag in ('agentic-light-v1','agentic light v1','agenticlight.app','agentic light.app','agenticlightruntime','nanolight','agentlight')):
                        if v not in json.dumps(tpl):return True
                elif visit(v):return True
        elif isinstance(x,list):return any(visit(y) for y in x)
        return False
    # Compare exact generated entries too because JSON string escaping may differ.
    for event,entries in obj.get('hooks',{}).items():
        for row in entries:
            if row not in tpl['hooks'].get(event,[]) and visit(row):return True
    return False
def plan(agents,args=None):
    if CONFIG.exists() or MANIFEST.exists():raise ValueError('Already configured. Use Start or Remove integrations first.')
    changes=[]
    # Catch old monitor integrations even if the new setup selects only one agent.
    # This reads only the three known hook configuration files.
    for agent,path in agent_targets().items():
        if path.exists() and old_install_conflict(read(path),template(agent,args)):
            raise ValueError('Another indicator hook is installed at '+str(path)+'. Remove the old installation first.')
    for agent in dict.fromkeys(agents):
        path=agent_targets()[agent];existed=path.exists();before=read(path);tpl=template(agent,args)
        if old_install_conflict(before,tpl):raise ValueError('Another Agentic Light/NanoLight hook exists at '+str(path)+'. Stop/remove the old installation by its own instructions first.')
        if agent=='copilot':
            if existed:raise ValueError('Existing Agentic Light Copilot file found; remove old setup first.')
            after=tpl
        else:after=modify(json.loads(json.dumps(before)),tpl)
        # An exact prior entry without our manifest indicates inconsistent installation, do not take ownership.
        if after==before or any(x in before.get('hooks',{}).get(e,[]) for e,rows in tpl['hooks'].items() for x in rows):
            raise ValueError('Existing matching hooks without manifest; remove old setup first: '+str(path))
        changes.append((agent,path,before,after,existed,tpl))
    return changes
def list_ports():
    from serial.tools import list_ports as lp
    return [{'device':p.device,'description':p.description,'hwid':p.hwid} for p in lp.comports()]
def apply(changes,selected,dry_run=False):
    if CONFIG.exists() or MANIFEST.exists():raise ValueError('Already configured.')
    if not dry_run:
        if selected not in list_ports():raise ValueError('Selected Nano metadata changed; refresh and confirm again.')
    for a,p,b,n,e,t in changes:
        if p.exists()!=e or read(p)!=b:raise ValueError('Settings changed since review: '+str(p))
    DATA.mkdir(parents=True,exist_ok=True)
    try:os.chmod(DATA,0o700)
    except OSError:pass
    with socket.socket() as s:s.bind(('127.0.0.1',0));port=s.getsockname()[1]
    cfg={'http_port':port,'token':secrets.token_urlsafe(32),'port':selected['device'] if selected else None,'hwid':selected['hwid'] if selected else None,'dry_run':dry_run}
    # Write journal before settings. Entries are exact owned hooks only; no original credentials copied into manifest.
    entries=[{'agent':a,'path':str(p),'template':t,'created':not e} for a,p,b,n,e,t in changes]
    write(MANIFEST,entries);write(CONFIG,cfg)
    for a,p,b,n,e,t in changes:
        if p.exists()!=e or read(p)!=b:raise ValueError('Settings changed; use Remove integrations to clear any applied entries.')
        write(p,n,backup=True)
def status():
    try:return hooks.request('/status')
    except Exception:return {'state':'idle','light':'O','device':'stopped','sessions':[]}
def start(args=None):
    global _child
    cfg=read(CONFIG)
    if not cfg:raise ValueError('Configure integrations first')
    if status()['device']!='stopped':return status()
    if _child is not None:
        _child.wait(timeout=8);_child=None
    flags=(subprocess.CREATE_NEW_PROCESS_GROUP|subprocess.CREATE_NO_WINDOW) if os.name=='nt' else 0
    with (DATA/'daemon.log').open('a') as log:
        proc=subprocess.Popen((args or runtime_args())+['daemon'],stdin=subprocess.DEVNULL,stdout=log,stderr=log,creationflags=flags,start_new_session=os.name!='nt')
    _child=proc
    for _ in range(100):
        result=status()
        if result['device'] not in ('stopped','connecting'):return result
        if proc.poll() is not None:raise ValueError('Runtime exited; check local daemon log.')
        time.sleep(.1)
    raise ValueError('Runtime start timed out. Check device and daemon log.')
def stop():
    global _child
    if status()['device']!='stopped':
        try:hooks.request('/stop',{})
        except Exception:pass
        for _ in range(80):
            if status()['device']=='stopped':break
            time.sleep(.1)
        else:raise ValueError('Service did not stop; retry before changing installation.')
    if _child is not None:
        # HTTP shutdown can finish before Windows releases the inherited log handle.
        # Wait for the actual owned process, never kill an arbitrary PID.
        _child.wait(timeout=8);_child=None
def remove():
    if not MANIFEST.exists():
        if CONFIG.exists():raise ValueError('Missing hook journal. Review settings manually.')
        return
    entries=json.loads(MANIFEST.read_text())
    # Preflight all conflicts before any mutation.
    for row in entries:
        p=P(row['path']);obj=read(p)
        if row['agent']=='copilot' and p.exists() and obj!=row['template']:raise ValueError('Copilot config edited: '+str(p)+'. Remove own hook manually, then retry.')
    stop()
    for row in entries:
        p=P(row['path']);obj=read(p)
        if not p.exists():continue
        if row['agent']=='copilot':
            p.rename(p.with_name(p.name+'.'+str(time.time_ns())+'.bak'));continue
        before=json.loads(json.dumps(obj));new=modify(obj,row['template'],True)
        if not new.get('hooks'):new.pop('hooks',None)
        if row['created'] and not new:p.rename(p.with_name(p.name+'.'+str(time.time_ns())+'.bak'))
        elif new!=before:write(p,new,backup=True)
    MANIFEST.unlink(missing_ok=True);CONFIG.unlink(missing_ok=True)
def test():
    results=[]
    try:
        for state in ('working','waiting','done','error'):
            hooks.request('/event',{'agent':'test','session':'nativecheck','state':state})
            results.append((state,status()['light']));time.sleep(.7)
    finally:hooks.request('/event',{'agent':'test','session':'nativecheck','state':'idle'})
    return results
