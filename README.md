# 동화중 2학년 2학기 기말 예상문제 (객관식)

중학교 2학년 2학기 기말고사 대비 객관식 예상문제 웹 시험지입니다.
7과목(국어·수학·영어·과학·역사·도덕·생활중국어) 128문항, 선지를 누르면 정답과 해설이 바로 열립니다.

- 웹 시험지: https://purejjihye7-collab.github.io/dh2-quiz/
- 파일 하나(`index.html`)로 된 정적 페이지이며, 외부 라이브러리나 서버가 필요하지 않습니다.

## 배포

- 배포: `bash deploy.sh` — 저장소 `purejjihye7-collab/dh2-quiz`의 **main과 gh-pages 두 브랜치에 같은 커밋을 올리고**, 주소가 200을 돌려줄 때까지 확인합니다.
- 배포 + 노션 링크: `bash publish.sh` — 배포가 200으로 끝난 뒤에만 노션 「동화중학교」·「📝 기출문제」 페이지에 링크를 넣습니다(이미 있으면 건너뜀).
- **GitHub Pages 소스는 `gh-pages` 브랜치 `/` 입니다.** Pickle의 GitHub 연결 토큰에 pages 권한이 없어 소스를 main으로 바꾸는 API 호출(`POST/PUT /repos/.../pages`)이 403으로 막히고, workflow 파일 푸시도 workflows 권한이 없어 거부됩니다. 그래서 gh-pages를 소스로 쓰고, main만 고치면 사이트가 바뀌지 않으므로 두 브랜치를 함께 올립니다.
- 문제를 고칠 때는 `index.html`을 고친 뒤 `bash publish.sh`를 한 번 돌리면 됩니다.
