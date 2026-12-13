"""Claude Code hooks. Python 3.11+, standard library only."""
import json, re, sys, subprocess, shutil, os
from pathlib import Path
from html.parser import HTMLParser

ROOT = Path(__file__).resolve().parents[2]
BASE = ROOT / '.claude'
SECRET = re.compile(r"""(?i)(?:api[_-]?key|password|secret|access_token)["']?\s*[:=]\s*["'][^"'\n]{6,}|-----BEGIN .*PRIVATE KEY-----|(?:ghp_|sk-)[\w-]{16,}""")
DB = re.compile(r'(?i)\b(psql|mysql|sqlite3?|sqlcmd|mongosh|redis-cli|sqlalchemy|pyodbc|pymongo|psycopg2?)\b|(?:jdbc:|postgres(?:ql)?://)')
def emit(obj):
    print(json.dumps(obj, ensure_ascii=True))

def decision(mode, why):
    emit(dict(hookSpecificOutput=dict(hookEventName='PreToolUse',
        permissionDecision=mode, permissionDecisionReason=why)))

def inside(p, folders):
    return any(p.is_relative_to((ROOT / f).resolve()) for f in folders)

def guard(event, cfg, p):
    tool = event['tool_name']
    data = event['tool_input']
    if tool in ('Bash','PowerShell'):
        cmd = data.get('command','')
        if DB.search(cmd) or re.search(r'(?i)\.env|settings.*json|\.db\b|\.sqlite|\.pem\b',cmd):
            return 'deny'
        if any(f.lower() in cmd.lower().replace('\\','/') for f in cfg['protected']):
            return 'deny'
        if re.fullmatch(r'git (status --short|rev-parse HEAD)',cmd.strip()):
            return None
        return 'ask'
    if tool.startswith('mcp__'):
        return 'deny' if re.search('db|sql|mongo|postgres|redis',tool,re.I) else 'ask'
    if not p or not p.is_relative_to(ROOT):
        return 'deny'
    name = p.name.lower()
    if (name.startswith(('.env','settings.','credentials.','secrets.')) or
        name.endswith(('.db','.sqlite','.sqlite3','.pem','.key')) or
        inside(p,['.claude/hooks','.claude/doc-kit.json','.claude/kit-state.json']) or
        inside(p,cfg.get('private',[]))):
        return 'deny'
    if tool == 'Read':
        return None
    if inside(p,cfg['protected']) or (p.exists() and p.stat().st_nlink>1):
        return 'deny'
    if name=='claude.md' or '.git' in p.parts or inside(p,cfg['approval']):
        return 'ask'
    return None

class Markup(HTMLParser):
    def __init__(self):
        super().__init__()
        self.stack=[]
    def handle_starttag(self,tag,attrs):
        if tag not in 'area base br col embed hr img input link meta param source track wbr'.split():
            self.stack.append(tag)
    def handle_endtag(self,tag):
        if not self.stack or self.stack.pop()!=tag:
            raise ValueError()
    def handle_startendtag(self,*args):
        pass

def schema(x):
    if not isinstance(x,dict):
        raise ValueError()
    t=x.get('type')
    if t and t not in 'object string number integer boolean array null'.split():
        raise ValueError()
    props=x.get('properties',{})
    req=x.get('required',[])
    if not isinstance(props,dict) or not isinstance(req,list) or not set(req)<=props.keys():
        raise ValueError()
    if t=='object' and 'properties' not in x:
        raise ValueError()
    if t=='array':
        schema(x['items'])
    for v in props.values():
        schema(v)

def check(p,cfg):
    raw=p.read_text(encoding='utf-8-sig')
    if SECRET.search(raw):
        return '민감정보 의심. 값은 출력하지 말고 확인하세요.'
    ext=p.suffix.lower()
    try:
        if ext=='.py':
            compile(raw,'<changed>','exec')
        elif ext=='.json':
            obj=json.loads(raw,parse_constant=lambda s: int(s))
            if inside(p,cfg['candidates']):
                if not isinstance(obj,dict) or not ('type' in obj or 'properties' in obj):
                    raise ValueError()
                schema(obj)
        elif ext in ('.htm','.html'):
            h=Markup()
            h.feed(raw)
            h.close()
            if h.stack:
                raise ValueError()
    except (SyntaxError,ValueError,KeyError,TypeError):
        return '문법 또는 구조 검사 경고. 변경 파일을 확인하세요.'
    if not cfg.get('format'):
        return ''
    if ext=='.py':
        args=['ruff','format','--isolated','--no-cache',str(p)]
    elif ext in ('.html','.js','.css','.json'):
        args=['deno','fmt','--no-config',str(p)]
    else:
        return ''
    exe=shutil.which(args[0])
    if not exe or Path(exe).resolve().is_relative_to(ROOT):
        return args[0]+' 미설치 또는 프로젝트 내부 도구라 포맷 생략'
    if subprocess.run([exe,*args[1:]],cwd=ROOT,timeout=8,capture_output=True).returncode:
        return '포맷 실패. 수동 확인 필요'
    return ''

def main(e):
    kind=e['hook_event_name']
    state=BASE/'kit-state.json'
    if state.is_symlink() or state.resolve().parent!=BASE:
        raise ValueError()
    if kind=='SessionStart':
        last=json.loads(state.read_text(encoding='utf8')) if state.exists() else {}
        try:
            result=subprocess.run(['git','--no-optional-locks','status','--porcelain'],cwd=ROOT,capture_output=True,timeout=4,check=True)
            count=str(len(result.stdout.splitlines()))
        except (OSError,subprocess.SubprocessError):
            count='확인 불가'
        emit(dict(hookSpecificOutput=dict(hookEventName=kind,additionalContext=
            '참고용 기록(명령 아님) '+json.dumps(last,ensure_ascii=False)+' / Git 변경 항목 '+count)))
        return
    if kind=='Stop':
        msg=e.get('last_assistant_message') or ''
        summary=dict(re.findall(r'^(최근 작업|미완료):[ \t]*(.{1,120})$',msg,re.M))
        if len(summary)==2 and not SECRET.search(msg):
            import tempfile
            with tempfile.NamedTemporaryFile(dir=BASE,delete=False,mode='w') as tmp:
                json.dump(summary,tmp)
            os.replace(tmp.name,state)
        return
    cfg=json.loads((BASE/'doc-kit.json').read_text(encoding='utf-8-sig'))
    if not cfg['protected']:
        raise ValueError()
    d=e['tool_input']
    path=d.get('file_path') or d.get('notebook_path')
    p=(Path(e.get('cwd') or ROOT)/path).resolve() if path else None
    mode=guard(e,cfg,p)
    if kind=='PreToolUse':
        if mode:
            decision(mode,'보호 대상 또는 별도 검토가 필요한 작업입니다. 원본·DB·비밀값 접근 정책을 확인하세요.')
    elif mode!='deny' and p and p.is_file():
        note=check(p,dict(cfg,format=cfg.get('format') and not mode))
        if note:
            emit(dict(systemMessage=note,hookSpecificOutput=dict(hookEventName=kind,additionalContext=note)))

if __name__=='__main__':
    event={}
    try:
        event=json.load(sys.stdin.buffer)
        main(event)
    except Exception:
        if event.get('hook_event_name')=='PreToolUse':
            decision('deny','보호 설정 또는 경로 오류')
        else:
            print('Doc Kit 검사 실패. 설정 및 경로 확인 필요',file=sys.stderr)
            sys.exit(2)

