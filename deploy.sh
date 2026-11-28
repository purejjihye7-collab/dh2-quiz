#!/usr/bin/env bash
# 객관식 웹 시험지(동화중2 루트 index.html, 가운중1 gaun1/index.html)를 GitHub Pages로 배포한다.
# 사용법: bash dh2-quiz-site/deploy.sh [repo이름]   (기본값: dh2-quiz)
#
# 배포 구조 (2026-11-28 확인):
#  - Pages 소스는 gh-pages 브랜치 / 이다. (Pickle의 GitHub 연결 토큰에는 pages 권한이 없어
#    소스를 main으로 바꾸는 API 호출이 403이 된다. 최초 활성화는 gh-pages 브랜치를 푸시했을 때
#    GitHub이 자동으로 켜 주었다.)
#  - 그래서 main과 gh-pages 두 브랜치에 같은 커밋을 올린다. main만 고치면 사이트는 안 바뀐다.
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
git -c user.name="$OWNER" -c user.email="$OWNER@users.noreply.github.com" \
    commit -q -m "객관식 웹 시험지 (동화중2 · 가운중1)" || echo "   (커밋할 변경 없음)"

echo "== 3) 푸시 (main + gh-pages, 같은 커밋)"
git remote remove origin 2>/dev/null
git remote add origin "https://github.com/$FULL.git"
if ! git push -u origin main --force 2>&1; then
  echo "!! main 푸시 실패."
  exit 3
fi
git branch -f gh-pages main
if ! git push origin gh-pages --force 2>&1; then
  echo "!! gh-pages 푸시 실패. (gh-pages가 Pages 소스이므로 사이트가 갱신되지 않습니다)"
  exit 3
fi

echo "== 4) GitHub Pages 상태"
if ! gh api "repos/$FULL/pages" --jq '"소스: \(.source.branch)\(.source.path) · 상태: \(.status) · 기본 빌드: \(.build_type)"' 2>/dev/null; then
  echo "!! Pages 사이트가 아직 없습니다. 이 토큰에는 pages 권한이 없어 API로 켤 수 없습니다."
  echo "   github.com/$FULL/settings/pages → Build and deployment → Source: 'Deploy from a branch',"
  echo "   Branch: gh-pages / (root) → Save 를 한 번 눌러 주세요. (이후로는 이 스크립트가 알아서 갱신합니다)"
  exit 4
fi

echo "== 5) 배포 확인 (최대 5분): $URL"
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
