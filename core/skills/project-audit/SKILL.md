---
name: project-audit
description: 구조와 데이터 흐름 진단
disable-model-invocation: true
---
읽기 전용으로 전체 구조와 문제를 분석한다. 수정하지 않는다.
대상과 범위는 $ARGUMENTS

앱 실행, 서버 조작, DB 및 인증 설정 접근 금지. 배포 폴더, 의존성, 생성물과 실제 데이터 내용은 제외한다. 소스와 기존 문서를 작은 단위로 읽는다. 중복 로직, 하드코딩, 긴 함수, 미사용 추정, 채점 불일치와 화면 계약 불일치를 확인한다. 문제별로 근거 경로, 중요도, 예상 영향, 해결안을 제시한다. 소스는 바꾸지 않는다.
docs 아래 문서 기준은 다음과 같다. 초기화 승인 후에는 10종을 구성하고 기존 내용은 보존한다. 근거가 없으면 미확인으로 표시한다. 동기화는 관련 문서만, 진단은 보고만 한다.
- architecture.md 진입점, 의존성, 함수와 모듈 관계, 기준 커밋
- data-flow.md 입력부터 결과까지 변환 단계
- api-map.md 내부 라우트 역할과 입출력 형식, 비밀값 제외
- schema-guide.md 타입, 필수 필드, 후보 관리
- evaluation-guide.md 정규화, 빈 값, 분모와 산식
- gt-guide.md 초안과 확정 및 보호 위치
- frontend-guide.md 화면, 이벤트와 저장 흐름
- glossary.md 업무 용어와 의미
- known-issues.md 문제별 근거와 개선안
- decisions.md 날짜, 결정과 이유, 가설 구분
