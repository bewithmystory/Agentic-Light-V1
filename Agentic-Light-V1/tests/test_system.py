"""Integration test in an isolated temporary clone. No agent or hardware touched."""
import json,os,pathlib,subprocess,sys,tempfile,shutil,time,urllib.request,urllib.error
source=pathlib.Path(__file__).resolve().parents[1]
with tempfile.TemporaryDirectory(prefix='agentic test ') as directory:
    tmp=pathlib.Path(directory); repo=tmp/'repo';repo.mkdir()
    for name in ('install.py','bridge.py','hooks.py','requirements.txt'):shutil.copy2(source/name,repo/name)
    env=dict(os.environ,CODEX_HOME=str(tmp/'codex'),CLAUDE_CONFIG_DIR=str(tmp/'claude'),COPILOT_HOME=str(tmp/'copilot'))
    for key,f in [('CODEX_HOME','hooks.json'),('CLAUDE_CONFIG_DIR','settings.json')]:
        p=pathlib.Path(env[key])/f;p.parent.mkdir();p.write_text(json.dumps({'permissions':{'deny':['Bash']},'hooks':{'Stop':[{'hooks':[{'type':'command','command':'existing'}]}]}}))
    def run(*a,answer=''):
        return subprocess.check_output([sys.executable,'install.py',*a],cwd=repo,env=env,input=answer,text=True)
    run('--dry-run',answer='n\n');assert not (repo/'.local').exists()
    run('--dry-run',answer='y\n')
    try:
        assert json.loads(run('status'))['device']=='simulation'
        def hook(agent,event,payload):
            if agent=='codex':conf=json.loads((tmp/'codex/hooks.json').read_text())['hooks'][event][-1]['hooks'][0]['command']
            elif agent=='claude':conf=json.loads((tmp/'claude/settings.json').read_text())['hooks'][event][-1]['hooks'][0]['command']
            else:conf=json.loads((tmp/'copilot/hooks/agentic-light-v1.json').read_text())['hooks'][event][0]['bash']
            return subprocess.check_output(conf,shell=True,cwd=repo,env=env,input=json.dumps(payload),text=True)
        def state():return json.loads(run('status'))
        for agent,event,session,want in [('codex','UserPromptSubmit','A','Y'),('claude','UserPromptSubmit','B','Y'),('codex','Stop','A','Y'),('copilot','userPromptSubmitted','C','Y'),('claude','PermissionRequest','B','B'),('copilot','errorOccurred','C','R'),('copilot','agentStop','C','B'),('claude','Stop','B','G'),('codex','SessionEnd','A','G'),('claude','SessionEnd','B','G'),('copilot','sessionEnd','C','O')]:
            assert json.loads(hook(agent,event,{'session_id':session,'prompt':'PRIVATE-SENTINEL','tool_input':{'secret':'PRIVATE-SENTINEL'}}))=={}
            result=state();assert result['light']==want,result
            assert 'PRIVATE-SENTINEL' not in json.dumps(result)
        run('event','--session','test-adapter','--state','working');assert state()['light']=='Y'
        run('event','--session','test-adapter','--state','idle');assert state()['light']=='O'
        cfg=json.loads((repo/'.local/config.json').read_text())
        try:urllib.request.urlopen(f"http://127.0.0.1:{cfg['http_port']}/status")
        except urllib.error.HTTPError as e:assert e.code==403
        else:raise AssertionError('Unauthenticated request accepted')
        run('test')
        run('stop');time.sleep(.7)
        assert json.loads(hook('codex','Stop',{'session_id':'A'}))=={}
        run('start');assert state()['device']=='simulation'
    finally:run('uninstall',answer='y\n')
    assert not (tmp/'copilot/hooks/agentic-light-v1.json').exists()
    for p in [tmp/'codex/hooks.json',tmp/'claude/settings.json']:
        d=json.loads(p.read_text());assert d['permissions']=={'deny':['Bash']};assert d['hooks']['Stop']==[{'hooks':[{'type':'command','command':'existing'}]}]
    assert not (repo/'.local/config.json').exists()
print('PASS: review decline, real simulated install/daemon, 11 actual generated hook transitions, adapter, anonymous rejection, offline hook, stop/restart, preserved unrelated settings, removal.')
