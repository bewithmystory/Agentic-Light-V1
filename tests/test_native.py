"""Packaged-app core via real runtime subprocess; no physical serial or real settings."""
import os,pathlib,tempfile,json,sys,subprocess
ROOT=pathlib.Path(__file__).resolve().parents[1]
sys.path.insert(0,str(ROOT))
import native_core as n
with tempfile.TemporaryDirectory(prefix='Agentic native test ') as tmp:
    d=pathlib.Path(tmp)
    os.environ.update(HOME=str(d),USERPROFILE=str(d),LOCALAPPDATA=str(d/'appdata'),XDG_DATA_HOME=str(d/'appdata'),
        CODEX_HOME=str(d/'codex'),CLAUDE_CONFIG_DIR=str(d/'claude'),COPILOT_HOME=str(d/'copilot'))
    n.setup_paths()
    targets=n.agent_targets()
    before={'permissions':{'deny':['Bash']},'hooks':{'Stop':[{'hooks':[{'type':'command','command':'existing'}]}]}}
    for a in ['codex','claude']:n.write(targets[a],before)
    old=json.loads(json.dumps(before))
    old['hooks']['Stop'].append({'hooks':[{'command':'/old/Agentic-Light-V1/.venv/bin/python /old/Agentic-Light-V1/hooks.py codex Stop'}]})
    n.write(targets['codex'],old)
    try:n.plan(['codex'])
    except ValueError:pass
    else:raise AssertionError('Old install conflict missed')
    n.write(targets['codex'],before)
    plan=n.plan(['codex','claude','copilot'])
    assert not n.CONFIG.exists() and not targets['copilot'].exists()
    n.apply(plan,None,dry_run=True)
    try:
        result=n.start();assert result['device']=='simulation',result
        def send_event(agent,event,payload):
            doc=json.loads(targets[agent].read_text())
            if agent=='copilot':entry=doc['hooks'][event][0];command=entry['powershell' if os.name=='nt' else 'bash']
            else:
                entry=doc['hooks'][event][-1]['hooks'][0]
                command=entry.get('commandWindows') if os.name=='nt' and agent=='codex' else entry['command']
            if agent=='claude':
                assert 'args' in entry, 'Claude hook must use direct exec'
                argv=[entry['command'],*entry['args']]
            elif os.name=='nt':
                argv=['pwsh','-NoProfile','-NonInteractive','-Command',command]
            else:argv=['sh','-c',command]
            result=subprocess.run(argv,input=json.dumps(payload),text=True,capture_output=True)
            assert result.returncode==0, (agent,event,result.returncode,result.stderr)
            assert json.loads(result.stdout)=={}
        for ag,ev,sess,expected in [('codex','UserPromptSubmit','A','Y'),('claude','UserPromptSubmit','B','Y'),('codex','Stop','A','Y'),('copilot','userPromptSubmitted','C','Y'),('copilot','errorOccurred','C','R'),('copilot','agentStop','C','Y'),('claude','PermissionRequest','B','B'),('claude','Stop','B','G'),('codex','SessionEnd','A','G'),('claude','SessionEnd','B','G'),('copilot','sessionEnd','C','O')]:
            send_event(ag,ev,{'session_id':sess,'prompt':'DO-NOT-LEAK'})
            state=n.status();assert state['light']==expected,state
            assert 'DO-NOT-LEAK' not in json.dumps(state)
        assert len(n.test())==4
        n.stop();assert n.status()['device']=='stopped'
        send_event('codex','Stop',{'session_id':'A'})
        n.start()
        try:n.plan(['codex'])
        except ValueError:pass
        else:raise AssertionError('Duplicate install not rejected')
    finally:
        # Explicit stop joins the process so Windows releases daemon.log before
        # TemporaryDirectory cleanup, even after a failed event assertion.
        try:n.stop()
        finally:n.remove()
    assert n.status()['device']=='stopped'
    assert json.loads(targets['codex'].read_text())==before
    assert json.loads(targets['claude'].read_text())==before
    assert not targets['copilot'].exists()
    assert not n.CONFIG.exists()
print('PASS native core: preview, old-install rejection, 11 generated hooks, priority, privacy, test, stop/start, duplicate rejection, settings preservation and removal.')
