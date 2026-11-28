#!/usr/bin/env bash
# 배포(deploy.sh) 후, 200 OK가 확인된 가운중1 주소를 노션 두 페이지에 넣는다.
# 이미 링크가 들어 있으면 중복해서 넣지 않고 확인만 한다.
# 사용법: bash dh2-quiz-site/publish-gaun1.sh [repo이름]
set -u
DIR="$(cd "$(dirname "$0")" && pwd)"
REPO_NAME="${1:-dh2-quiz}"
URL="https://purejjihye7-collab.github.io/$REPO_NAME/gaun1/"

# 2026-11-28 확인한 페이지 ID (페이지 ID여야 한다)
PAGE_SCHOOL="41f32add-8b3b-8042-98df-c0cdf5961a9a"   # 가운중학교
PAGE_EXAM="41f32add-8b3b-81ff-bc66-ea157542b9ba"     # 📝 기출문제
# 링크를 넣을 자리: 가운중학교는 '기출문제 바로가기' 항목 뒤, 기출문제는 첫 안내 문단 뒤
AFTER_SCHOOL="41f32add-8b3b-8143-be5b-f7959ce72846"
AFTER_EXAM="41f32add-8b3b-810e-b854-fcc29414f204"

LINE="- 🌐 [**가운중1 객관식 웹 시험지 바로 풀기**]($URL) · 6과목 107문항, 선지를 누르면 정답·해설이 바로 열립니다 (파일 다운로드 없음)"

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

add_link() { # $1 페이지ID, $2 뒤에 넣을 블록ID, $3 페이지 이름
  if notion pages inspect "$1" 2>/dev/null | grep -qF "$URL"; then
    echo "   - $3: 이미 링크가 있습니다 (건너뜀)"
    return 0
  fi
  notion blocks append "$1" --after "$2" --markdown "$LINE" \
    --write-request-summary "$3 페이지에 가운중1 객관식 웹 시험지 링크 추가" >/dev/null && \
    echo "   - $3: 링크 추가"
}

echo "== 노션 1/2 · 2/2"
add_link "$PAGE_SCHOOL" "$AFTER_SCHOOL" "가운중학교"
add_link "$PAGE_EXAM" "$AFTER_EXAM" "📝 기출문제"

echo "== 확인"
for p in "$PAGE_SCHOOL" "$PAGE_EXAM"; do
  if notion pages inspect "$p" 2>/dev/null | grep -qF "$URL"; then
    echo "   OK $p"
  else
    echo "!! $p 에 링크가 없습니다"
    exit 6
  fi
done
echo "완료: $URL"
