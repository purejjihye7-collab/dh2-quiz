#!/usr/bin/env bash
# 동화중2 객관식 웹 시험지를 GitHub Pages로 배포한다.
# 사용법: bash dh2-quiz-site/deploy.sh [repo이름]   (기본값: dh2-quiz)
# 전제: 이 저장소에 대한 쓰기 권한이 Pickle의 GitHub 연결에 있어야 한다.
set -u
REPO_NAME="${1:-dh2-quiz}"
OWNER="purejjihye7-collab"
FULL="$OWNER/$REPO_NAME"
SITE_DIR="$(cd "$(dirname "$0")" && pwd)"
URL="https://$OWNER.github.io/$REPO_NAME/"
cd "$SITE_DIR" || exit 1

echo "== 1) 저장소 접근 확인: $FULL"
if ! gh api "repos/$FULL" --jq '.full_name' 2>&1; then
  echo "!! 저장소에 접근할 수 없습니다. github.com에서 $REPO_NAME 저장소를 만들고 Pickle GitHub 연결에 추가해 주세요."
  exit 2
fi

echo "== 2) 파일 커밋"
touch .nojekyll
git init -q 2>/dev/null
git branch -M main 2>/dev/null
git add -A
git -c user.name="purejjihye7-collab" -c user.email="purejjihye7-collab@users.noreply.github.com" \
    commit -q -m "동화중2 기말 예상문제 객관식 웹 시험지" || echo "   (커밋할 변경 없음)"

echo "== 3) 푸시"
git remote remove origin 2>/dev/null
git remote add origin "https://github.com/$FULL.git"
if ! git push -u origin main --force 2>&1; then
  echo "!! 푸시 실패. 저장소가 비어 있지 않고 기본 브랜치가 main이 아닐 수 있습니다."
  exit 3
fi

echo "== 4) GitHub Pages 활성화"
gh api -X POST "repos/$FULL/pages" -f "source[branch]=main" -f "source[path]=/" 2>&1 | head -5
gh api "repos/$FULL/pages" --jq '.html_url, .status' 2>&1

echo "== 5) 배포 확인 (최대 5분)"
for i in $(seq 1 60); do
  code=$(curl -s -o /dev/null -w '%{http_code}' "$URL")
  echo "   [$i] $URL -> $code"
  if [ "$code" = "200" ]; then
    echo "OK: $URL"
    exit 0
  fi
  sleep 5
done
echo "!! 5분 안에 200이 확인되지 않았습니다. 빌드 로그: gh api repos/$FULL/pages/builds/latest"
exit 4
