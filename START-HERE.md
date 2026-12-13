# 회사에서 시작하기

회사에서 승인한 ZIP을 풀고 기존 프로젝트 바로 아래에 claude-doc-kit 폴더를 둔다. -main 접미사를 제거한다. 기존 폴더와 합치지 않는다. 프로젝트 루트의 VS Code 터미널에서 작업한다. 배포 폴더와 .claude/doc-kit.json, .claude/kit-state.json 및 로컬 설정은 Git에 올리지 않는다. 로컬 제외 규칙과 회사의 백업 위치 정책을 먼저 확인한다.

## 1. 설치 전 Claude Code에 붙여넣기

~~~text
환경 구성만 진행해. claude-doc-kit의 README.md, START-HERE.md, setup_kit.py와 core, profiles/upstage를 검토해. 기존 스킬, 규칙, 에이전트 이름과 충돌 여부만 확인해. 설정과 .env, 실제 데이터, DB를 열지 마. 소스 수정, 앱 실행, 서버 조작, 네트워크 호출은 하지 마. 누락된 중요한 결정과 설치 충돌만 알려주고 기다려.
~~~

## 2. 백업과 설치

Python 3.11 이상을 사용한다. backup은 프로젝트 바로 바깥의 새 폴더로 CLAUDE.md를 복사하고 원본과 대조한다. 출력된 위치를 보관한다. 실패하면 진행하지 않는다.

~~~powershell
python claude-doc-kit/setup_kit.py backup
python claude-doc-kit/setup_kit.py upstage
~~~

다른 프로젝트에서는 upstage 대신 core를 사용한다. CONFLICT는 자동으로 변경되지 않는다. v0.2가 있다면 특히 upstage-workflow.md와 kit.md의 중복, up-notes 변경을 대조해 승인 후 통합한다. NEW 목록을 확인한 뒤 실행한다.

~~~powershell
python claude-doc-kit/setup_kit.py upstage --apply
~~~

## 3. 새 세션에서 실행

~~~text
/project-init CLAUDE.md 백업 결과는 [실제 확인한 결과]야. 프로젝트를 심층 분석하고 기존 지침의 재구성안과 보호 경로 후보를 제시해. GT와 스키마 원본은 항상 보호해. 승인 전에는 어떤 파일도 바꾸지 마. 분석 결과와 제안을 분리해줘.
~~~

검토 후 필요한 부분만 승인한다.

~~~text
합의한 지침 재구성과 지식 문서 작성만 승인해. 백업 후 원본 변경이 없음을 확인해. 기존 기능과 설정은 유지하고 변경 목록을 보고해. 실제 경로로 아래 훅 설정 초안을 제시해. 비밀값을 포함하지 마.
~~~

## 4. 보호 경로 확정 후 훅 연결

아래는 예시다. 실제 프로젝트 기준 상대 경로로 바꿔 .claude/doc-kit.json에 UTF-8로 저장한다. protected에는 모든 원본, private에는 인증 설정, approval에는 기존 평가 결과, candidates에는 별도 스키마 후보 경로를 넣는다. 원본과 후보 경로를 겹치지 않게 한다. v0.3은 Git Bash 방식의 명령 확장과 PATH의 python을 전제로 한다.

~~~json
{
  "protected": ["data/gt", "schemas/original"],
  "private": ["config/api.json"],
  "approval": ["results"],
  "candidates": ["schemas/candidates"],
  "format": true
}
~~~

~~~powershell
python claude-doc-kit/setup_kit.py hooks
python claude-doc-kit/setup_kit.py hooks --apply
~~~

기존 .claude/settings.local.json이 있으면 출력만 한다. 이 경우 사용자가 로컬 편집기에서 기존 hooks의 이벤트 배열에 새 항목만 한 번씩 추가한다. 기존 설정이나 API 값을 대화에 붙이지 않는다. 설정이 없으면 --apply가 훅 전용 파일을 새로 만든다. 프로젝트의 기존 settings.json은 그대로 유지한다.

## 5. 재시작 후 점검

/hooks와 /agents에서 등록 여부를 확인한다. 회사 정책에서 차단되면 우회하지 않는다. 실제 보호 파일로 수정 실험을 하지 않는다.

~~~text
/project-status 현재 인계 요약과 미완료, Git 상태만 알려줘. 파일을 수정하지 마.
~~~

~~~text
/up-brief 가상의 검수 화면에서 다음 문서로 이동하는 버튼을 설계하고 싶어. 중요한 예외와 결정만 물어보고 기다려.
~~~

원복 시 새로 추가한 훅 항목부터 제거한 다음 설치 시 ADDED로 기록된 파일만 변경 여부를 비교해 원복한다. CLAUDE.md는 이후 편집을 확인한 뒤 백업과 병합한다.
