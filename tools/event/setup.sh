#!/bin/sh
# 새 대화에서 홍보 페이지 작업을 시작할 때 한 번 실행한다.
pip install -q fonttools brotli playwright --break-system-packages 2>/dev/null
python3 -m playwright install chromium >/dev/null 2>&1 || true
echo "ok: fonttools, playwright 준비. 글꼴 갱신은 python3 tools/event/fontsub.py <파일>"
