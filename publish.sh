#!/usr/bin/env bash
# 배포(deploy.sh) 후, 200 OK가 확인된 주소로 노션 두 페이지 상단에 링크를 넣는다.
# 사용법: bash dh2-quiz-site/publish.sh [repo이름]
set -u
DIR="$(cd "$(dirname "$0")" && pwd)"
REPO_NAME="${1:-dh2-quiz}"
URL="https://purejjihye7-collab.github.io/$REPO_NAME/"

echo "== 배포"
if ! bash "$DIR/deploy.sh" "$REPO_NAME"; then
  code=$?
  echo "!! 배포 실패(코드 $code). 노션 반영은 하지 않습니다."
  exit "$code"
fi

echo "== 배포 주소 재확인: $URL"
code=$(curl -s -o /dev/null -w '%{http_code}' "$URL")
if [ "$code" != "200" ]; then
  echo "!! $URL 이 $code — 노션에 죽은 링크를 넣지 않습니다."
  exit 5
fi

echo "== 노션 1/2: 동화중학교 페이지"
notion blocks append 41f32add-8b3b-819c-a28e-e64204ff28b2 \
  --markdown "- 🌐 [<b>동화중2 객관식 웹 시험지 바로 풀기</b>]($URL) · 7과목 128문항, 누르면 정답·해설이 바로 열립니다 (파일 다운로드 없음)" \
  --write-request-summary "동화중학교 페이지 상단에 예원이 바로 풀 수 있는 객관식 웹 시험지 링크 추가"

echo "== 노션 2/2: 기출문제 페이지"
notion blocks append 41f32add-8b3b-81e4-8a3c-d632b3e2d4fc \
  --markdown "- 🌐 [<b>동화중2 객관식 웹 시험지 바로 풀기</b>]($URL) · 7과목 128문항, 누르면 정답·해설이 바로 열립니다 (파일 다운로드 없음)" \
  --write-request-summary "기출문제 페이지 상단에 객관식 웹 시험지 링크 추가"

echo "== 확인"
notion pages inspect 41f32add-8b3b-807d-96e9-f4f8d3c0667d | grep -F "웹 시험지" || true
notion pages inspect 41f32add-8b3b-814b-a92d-e47eae265fd9 | grep -F "웹 시험지" || true
