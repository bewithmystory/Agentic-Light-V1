"""Translate event metadata only; stdout never contains any permission decision."""
import hashlib,json,sys,urllib.request
from pathlib import Path
CONFIG=Path(__file__).resolve().parent/'.local'/'config.json'
MAP={
 'codex':{'UserPromptSubmit':'working','PreToolUse':'working','PermissionRequest':'waiting','PostToolUse':'working','Stop':'done','Interrupt':'idle','SessionEnd':'idle'},
 'claude':{'UserPromptSubmit':'working','PermissionRequest':'waiting','PostToolUse':'working','Stop':'done','StopFailure':'error','Interrupt':'idle','SessionEnd':'idle','Notification':None},
 'copilot':{'userPromptSubmitted':'working','postToolUse':'working','agentStop':'done','errorOccurred':'error','sessionEnd':'idle','notification':None},
}
def translate(agent,event,p):
    state=MAP.get(agent,{}).get(event)
    if agent=='codex' and event=='PostModelRequest':
        state={'failed':'error','cancelled':'idle'}.get(p.get('status'),'working')
    if event in ('Notification','notification') and p.get('notification_type') in ('permission_prompt','elicitation_dialog'):state='waiting'
    session=p.get('session_id') or p.get('sessionId') or p.get('conversation_id')
    if state and isinstance(session,str) and session:
        return {'agent':agent,'session':hashlib.sha256(session.encode()).hexdigest()[:24],'state':state}
def request(path,body=None,timeout=.4):
    cfg=json.loads(CONFIG.read_text())
    data=json.dumps(body).encode() if body is not None else None
    req=urllib.request.Request(f"http://127.0.0.1:{cfg['http_port']}"+path,data=data,headers={'Authorization':'Bearer '+cfg['token'],'Content-Type':'application/json'})
    with urllib.request.build_opener(urllib.request.ProxyHandler({})).open(req,timeout=timeout) as r:return json.loads(r.read())
def main():
    try:
        agent,event=sys.argv[1:3]
        raw=sys.stdin.buffer.read(1048577)
        if len(raw)>1048576:return
        p=json.loads(raw)
        if isinstance(p,dict):
            body=translate(agent,event,p)
            if body:request('/event',body)
    except Exception:pass
    finally:print('{}')
if __name__=='__main__':main()
