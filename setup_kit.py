"""Run from the target project root. No network or package installation."""
import sys, json, shutil, tempfile, filecmp
from pathlib import Path

kit=Path(__file__).resolve().parent
root=Path.cwd().resolve()
base=root/'.claude'
def require(ok,why):
    if not ok:
        raise SystemExit(why)
def new(p,data):
    require(p.resolve().is_relative_to(root) and not p.is_symlink(),'Unsafe destination')
    p.parent.mkdir(parents=True,exist_ok=True)
    with p.open('x',encoding='utf8') as f:
        f.write(json.dumps(data,indent=2,ensure_ascii=False))
require(root!=kit and root not in kit.parents[1:] and kit not in root.parents,'Run at target root')
require(base.resolve()==base,'Check .claude link')
action=sys.argv[1] if len(sys.argv)>1 else 'help'
if action=='backup':
    src=root/'CLAUDE.md'
    if not src.exists():
        print('No CLAUDE.md')
    else:
        require(src.resolve()==src and src.is_file(),'Unsafe source')
        folder=Path(tempfile.mkdtemp(prefix='doc-kit-',dir=root.parent))
        copy=folder/'CLAUDE.md'
        shutil.copy2(src,copy)
        require(filecmp.cmp(src,copy,shallow=False),'Backup mismatch')
        print('Verified backup',copy)
elif action in ('core','upstage'):
    layers=[kit/'core']
    if action=='upstage':
        layers.append(kit/'profiles/upstage')
    plan=[(p,base/p.relative_to(layer)) for layer in layers for p in layer.rglob('*')
          if p.is_file() and p.suffix in ('.py','.md') and not p.is_symlink()]
    for src,dst in plan:
        require(dst.resolve()==dst and not dst.is_symlink(),'Linked path')
        if dst.exists():
            print('KEEP' if filecmp.cmp(src,dst,shallow=False) else 'CONFLICT',dst)
            continue
        if '--apply' in sys.argv:
            dst.parent.mkdir(parents=True,exist_ok=True)
            with dst.open('xb') as f:
                f.write(src.read_bytes())
            print('ADDED',dst)
        else:
            print('NEW',dst)
elif action=='hooks':
    cfg=json.loads((base/'doc-kit.json').read_text(encoding='utf-8-sig'))
    require(cfg['protected'] and cfg['candidates'],'Missing paths')
    for key in ('protected','private','approval','candidates'):
        require(isinstance(cfg[key],list),'Expected path array')
        for name in cfg[key]:
            p=(root/name).resolve()
            require(name and not Path(name).anchor and p!=root and p.is_relative_to(root),'Invalid path')
            if key=='protected':
                require(p.exists(),'Missing original path')
    require((base/'hooks/doc_kit.py').is_file(),'Install kit first')
    hooks={}
    for event,matcher in [('PreToolUse','^(Read|Edit|Write|NotebookEdit|Bash|PowerShell|mcp__.*)$'),
                          ('PostToolUse','^(Edit|Write|NotebookEdit)$'),('SessionStart',''),('Stop','')]:
        item={'hooks':[{'type':'command','command':'python "$CLAUDE_PROJECT_DIR/.claude/hooks/doc_kit.py"','timeout':15}]}
        if matcher:
            item['matcher']=matcher
        hooks[event]=[item]
    target=base/'settings.local.json'
    if target.exists() or '--apply' not in sys.argv:
        print('Manual merge only if settings.local.json exists')
        print(json.dumps({'hooks':hooks},indent=2))
    else:
        new(target,{'hooks':hooks})
        print('Created',target)
else:
    print('backup | core | upstage | hooks [--apply]')
