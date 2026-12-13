# 객관식 웹 시험지 (동화중2 · 가운중1)

중학교 기말고사 대비 객관식 예상문제 웹 시험지 두 개가 한 저장소에 있습니다. 각각 파일 하나(`index.html`)로 된 정적 페이지이며, 외부 라이브러리나 서버가 필요하지 않습니다.

| 시험지 | 주소 | 구성 |
| --- | --- | --- |
| 동화중 2학년 2학기 기말 (1회차) | https://purejjihye7-collab.github.io/dh2-quiz/ | 7과목(국어·수학·영어·과학·역사·도덕·생활중국어) 128문항 |
| 동화중2 2차 예상문제 (2회차, `dh2-2/index.html`) | https://purejjihye7-collab.github.io/dh2-quiz/dh2-2/ | 7과목 140문항 · 과목별 100점 만점 (12/13 밤에 도덕·과학·영어·생활중국어·역사 5과목 합침) |
| 가운중 1학년 2학기 기말 (`gaun1/index.html`) | https://purejjihye7-collab.github.io/dh2-quiz/gaun1/ | 6과목(국어·수학·영어·과학·사회·도덕) 107문항 |

두 시험지 모두 선지를 누르면 정답과 해설이 바로 열립니다.

## 결과 제출 (2026-11-28 추가)

- 과목을 채점하면 점수 카드 아래에 **「📤 주디에게 결과 제출」**(응시자 입력칸, 기본값 `예원`)과 **「📋 결과 복사」** 버튼이 나옵니다.
- 제출하면 응답한 모든 과목의 점수, 맞힌/틀린 문항 번호, 선택한 답과 정답, 보낸 시각을 JSON으로 묶어 `https://ntfy.sh/dh2quiz-45bc255b9eb8ea02e48ca28a` 로 POST 합니다(로그인·키 없음). `index.html`의 `COLLECT` 객체가 유일한 설정 지점입니다.
- 왜 ntfy인가: 지혜님 구글 저장공간이 100%(15GB/15GB)라 Google Form·시트를 새로 만들 수 없습니다(`forms.create` → 500 backendError, `sheets.create` → 403). 용량이 확보되면 `COLLECT.form` 에 `{action:'...formResponse', entries:{memo:'entry.NNN', ...}}` 를 채우면 폼으로도 함께 전송됩니다(코드는 이미 있음).
- 토픽 보관은 12시간이라, `scheduled-actions/📊-동화중2-웹-시험지-제출-확인` 작업이 30분마다 새 제출을 확인해 `reports/동화중2-웹-시험지-제출기록.md` 에 남깁니다(공개 저장소 밖). 그 작업을 지우면 결과도 12시간 뒤 사라집니다.
- 공개 페이지이므로 실명·연락처 같은 개인정보는 넣지 않습니다(응시자 칸도 `예원`처럼 이름만).

## dh2-2 (2회차) 페이지 (2026-12-13)

- `dh2-2/index.html`은 `dh2-2/gen.py`가 만든다(손으로 고치지 말고 gen.py를 고쳐 다시 돌린다).
- 국어·수학 문항은 gen.py 안(`KOR`·`MAT`), 나머지 5과목 문항은 `work/dh2-2-rest/*.json`(도덕=moral, 과학=science, 영어=english, 생활중국어=chinese, 역사=history)이 원본이다.
- 탭 순서는 시험 일정 순: 국어·수학(12/14) → 도덕·과학·영어(12/15) → 생활중국어·역사(12/16).
- 7과목 모두 20문항, 배점 합계 100점(`data-pts`/`data-points` 둘 다 기록), `data-max="100"`. `gen.py`의 `section()`이 문항 수·배점을 검사한다.
- `localStorage` 키는 1회차와 분리된 `dh2_v2_2cha_state`·`dh2_v2_2cha_memo`.

## 가운중1 시험지 (2026-11-28 추가)

- 노션 「가운중학교 → 📝 기출문제」의 6과목 예상문제에서 **객관식 107문항만** 옮겨 만들었습니다(서술형 25문항 제외). 원문 문항 번호를 그대로 씁니다.
- `localStorage` 키는 `gaun1-quiz-v1`·`gaun1-memo-v1`로 동화중2 페이지와 분리되어 있습니다.
- 결과 제출은 같은 ntfy 토픽으로 가되 `kind: "gaun1-quiz-result"`, `school: "가운중1"`, 본문 머리말 `[가운중1 웹 시험지 결과]`로 구분됩니다.
- 과학·사회·도덕 페이지에는 문항별 배점이 없어, 그 과목은 점수 대신 문항 수로 채점합니다.
- 노션 링크 넣기: `bash publish-gaun1.sh`

## 배포

- 배포: `bash deploy.sh` — 저장소 `purejjihye7-collab/dh2-quiz`의 **main과 gh-pages 두 브랜치에 같은 커밋을 올리고**, 주소가 200을 돌려줄 때까지 확인합니다.
- 배포 + 노션 링크: `bash publish.sh` — 배포가 200으로 끝난 뒤에만 노션 「동화중학교」·「📝 기출문제」 페이지에 링크를 넣습니다(이미 있으면 건너뜀).
- **GitHub Pages 소스는 `gh-pages` 브랜치 `/` 입니다.** Pickle의 GitHub 연결 토큰에 pages 권한이 없어 소스를 main으로 바꾸는 API 호출(`POST/PUT /repos/.../pages`)이 403으로 막히고, workflow 파일 푸시도 workflows 권한이 없어 거부됩니다. 그래서 gh-pages를 소스로 쓰고, main만 고치면 사이트가 바뀌지 않으므로 두 브랜치를 함께 올립니다.
- 문제를 고칠 때는 `index.html`을 고친 뒤 `bash publish.sh`를 한 번 돌리면 됩니다.
