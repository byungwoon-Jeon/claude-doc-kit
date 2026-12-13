import json, subprocess, sys, tempfile, shutil
from pathlib import Path
with tempfile.TemporaryDirectory() as tmp:
    root=Path(tmp)/'sample project'
    root.mkdir()
    kit=root/'claude-doc-kit'
    for name in ('core','profiles'):
        shutil.copytree(Path(__file__).resolve().parent/name,kit/name)
    shutil.copy2(Path(__file__).with_name('setup_kit.py'),kit)
    def run(script,*args,data=None):
        r=subprocess.run([sys.executable,script,*args],cwd=root,input=json.dumps(data).encode(),capture_output=True)
        assert not r.returncode,r.stderr
        return r.stdout
    setup=kit/'setup_kit.py'
    base=root/'.claude'
    (root/'CLAUDE.md').write_text('original')
    run(setup,'backup')
    assert next(Path(tmp).glob('doc-kit-*/CLAUDE.md')).read_text()=='original'
    run(setup,'upstage')
    assert not base.exists()
    run(setup,'upstage','--apply')
    assert len(list((base/'agents').glob('*.md')))==11
    assert len(list((base/'skills').glob('*/SKILL.md')))==10
    assert b'ADDED' not in run(setup,'upstage','--apply')
    for d in ['gt','schemas','candidate']:
        (root/d).mkdir()
    (base/'doc-kit.json').write_text(json.dumps(dict(protected=['gt','schemas'],approval=['results'],private=['config'],candidates=['candidate'],format=False)))
    run(setup,'hooks','--apply')
    settings=base/'settings.local.json'
    old=settings.read_bytes()
    assert len(json.loads(old)['hooks'])==4
    run(setup,'hooks','--apply')
    assert old==settings.read_bytes()
    def hook(ev='PreToolUse',path='x.py',tool='Edit',cmd='',**kw):
        return run(base/'hooks/doc_kit.py',data=dict(hook_event_name=ev,tool_name=tool,tool_input=dict(file_path=path,command=cmd),**kw))
    for p in ['gt/a.json','schemas/a.json','.env','config/key','../outside','.claude/settings.json']:
        assert b'deny' in hook(path=p),p
    for p in ['results/a','CLAUDE.md','.git/config']:
        assert b'ask' in hook(path=p)
    assert not hook()
    assert b'deny' in hook(tool='Bash',cmd='sqlite3 test.db')
    assert b'ask' in hook(tool='Bash',cmd='restart server')
    for p,s in [('x.py','if :'),('x.json','{'),('candidate/a.json','{"type":"array"}'),('x.html','<p></div>'),('a.txt','password="dummy-value"')]:
        (root/p).write_text(s)
        assert b'systemMessage' in hook('PostToolUse',p),p
    (root/'x.py').write_text('x=1')
    assert not hook('PostToolUse')
    hook('Stop',last_assistant_message='최근 작업: test-summary\n미완료: none')
    assert b'test-summary' in hook('SessionStart')
    print('OK')
