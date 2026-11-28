# 동화중 2학년 2학기 기말 예상문제 (객관식)

중학교 2학년 2학기 기말고사 대비 객관식 예상문제 웹 시험지입니다.
7과목(국어·수학·영어·과학·역사·도덕·생활중국어) 128문항, 선지를 누르면 정답과 해설이 바로 열립니다.

- 웹 시험지: https://purejjihye7-collab.github.io/dh2-quiz/
- 파일 하나(`index.html`)로 된 정적 페이지이며, 외부 라이브러리나 서버가 필요하지 않습니다.

## 결과 제출 (2026-11-28 추가)

- 과목을 채점하면 점수 카드 아래에 **「📤 주디에게 결과 제출」**(응시자 입력칸, 기본값 `예원`)과 **「📋 결과 복사」** 버튼이 나옵니다.
- 제출하면 응답한 모든 과목의 점수, 맞힌/틀린 문항 번호, 선택한 답과 정답, 보낸 시각을 JSON으로 묶어 `https://ntfy.sh/dh2quiz-45bc255b9eb8ea02e48ca28a` 로 POST 합니다(로그인·키 없음). `index.html`의 `COLLECT` 객체가 유일한 설정 지점입니다.
- 왜 ntfy인가: 지혜님 구글 저장공간이 100%(15GB/15GB)라 Google Form·시트를 새로 만들 수 없습니다(`forms.create` → 500 backendError, `sheets.create` → 403). 용량이 확보되면 `COLLECT.form` 에 `{action:'...formResponse', entries:{memo:'entry.NNN', ...}}` 를 채우면 폼으로도 함께 전송됩니다(코드는 이미 있음).
- 토픽 보관은 12시간이라, `scheduled-actions/📊-동화중2-웹-시험지-제출-확인` 작업이 30분마다 새 제출을 확인해 `reports/동화중2-웹-시험지-제출기록.md` 에 남깁니다(공개 저장소 밖). 그 작업을 지우면 결과도 12시간 뒤 사라집니다.
- 공개 페이지이므로 실명·연락처 같은 개인정보는 넣지 않습니다(응시자 칸도 `예원`처럼 이름만).

## 배포

- 배포: `bash deploy.sh` — 저장소 `purejjihye7-collab/dh2-quiz`의 **main과 gh-pages 두 브랜치에 같은 커밋을 올리고**, 주소가 200을 돌려줄 때까지 확인합니다.
- 배포 + 노션 링크: `bash publish.sh` — 배포가 200으로 끝난 뒤에만 노션 「동화중학교」·「📝 기출문제」 페이지에 링크를 넣습니다(이미 있으면 건너뜀).
- **GitHub Pages 소스는 `gh-pages` 브랜치 `/` 입니다.** Pickle의 GitHub 연결 토큰에 pages 권한이 없어 소스를 main으로 바꾸는 API 호출(`POST/PUT /repos/.../pages`)이 403으로 막히고, workflow 파일 푸시도 workflows 권한이 없어 거부됩니다. 그래서 gh-pages를 소스로 쓰고, main만 고치면 사이트가 바뀌지 않으므로 두 브랜치를 함께 올립니다.
- 문제를 고칠 때는 `index.html`을 고친 뒤 `bash publish.sh`를 한 번 돌리면 됩니다.
