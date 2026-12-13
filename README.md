# Claude Doc Kit v0.3

문서 AI 프로젝트용 한국어 Claude Code 환경. [ZIP 받기](https://github.com/byungwoon-Jeon/claude-doc-kit/archive/refs/heads/main.zip) · [회사에서 붙여넣을 프롬프트와 설치 순서](START-HERE.md)

## 구성

| 선택 | 명령 | 전문가 |
|---|---|---|
| core | /project-init, /project-sync, /project-status, /project-audit, /up-brief, /up-report, /up-notes, /up-ui | 구조 분석, 코드 검토, HTML, 보고서, 디버깅, 지식 관리 |
| upstage 추가 | /up-eval, /up-schema | 평가, 스키마, GT 검증, 오류 분석, 비판적 검토 |

설치 도구에서 upstage를 선택하면 core도 포함한다. 원본을 열람하는 분석과 후보 작성은 분리한다. 에이전트는 읽기 전용으로 제안하고 메인이 반영한다. 한 번에 최대 2개 위임은 행동 지침이며 런타임 제한은 아니다.

## 사용 예시

- /up-brief 검수 화면에 다음 문서 버튼을 넣고 싶어. 중요한 결정만 물어봐.
- /up-eval 지정한 결과와 정답을 비교하고 핵심 필드 회귀를 알려줘. 모델 교체 결정용이라 반론도 검토해줘.
- /up-schema 오답 사례를 보고 날짜 필드 설명의 개선 후보와 부작용을 제시해줘.
- /up-report 위 결과로 팀장님께 보낼 본문을 써줘. 전체 성능보다 검수 부담과 추가 검증 필요성에 집중해줘.
- /project-sync 최근 변경이 영향을 준 문서만 갱신해줘.

## 자동화 범위

- PreToolUse는 등록 경로의 직접 편집을 차단하고 평가 결과, CLAUDE.md, Git 설정과 일반 셸 실행에는 검토를 요청한다. 알려진 DB 명령은 거부한다. GT와 스키마는 지정한 범위에서 읽을 수 있다.
- PostToolUse는 편집된 UTF-8 파일의 Python 문법, JSON 파싱, 후보 경로의 기본 JSON Schema 구조, HTML 태그 짝, 일부 비밀값 패턴을 검사한다. 전용 스키마 전체 규격과 HTML 표준 검증은 아니다. 경고는 저장을 되돌리지 않는다. format이 true이면 PATH의 Ruff(Python), Deno(HTML/JS/CSS/JSON)를 사용한다. 외부 도구는 설치하지 않는다.
- Stop은 마지막 답변의 인계 두 줄만 로컬에 저장한다. SessionStart는 저장된 요약과 Git 상태 건수를 제공한다. 중요 지식 기록과 종료 보고는 모델 지침으로 처리한다.
- 훅은 보조 수단이다. 셸 내부의 간접 실행, 다른 도구, 연결된 서비스까지 완전히 차단하지 못한다. 원본은 운영체제에서 읽기 전용으로 두고 DB 권한을 부여하지 않는다. 회사 정책과 기존 차단 설정을 유지한다.

Python 3.11 이상에서 python test_kit.py로 임시 프로젝트 검사를 수행한다. [Claude Code Hooks](https://code.claude.com/docs/en/hooks) · [Subagents](https://code.claude.com/docs/en/sub-agents)
