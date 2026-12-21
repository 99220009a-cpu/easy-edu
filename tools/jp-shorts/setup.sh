#!/bin/sh
# 새 대화의 작업 공간에 쇼츠 제작 도구를 원래 경로로 복사한다.
D=$(cd "$(dirname "$0")" && pwd)
mkdir -p /home/claude/jp /home/claude/gs
cp "$D/common.py" /home/claude/
cp "$D/jp/"*.py /home/claude/jp/
cp "$D/gs/"*.py /home/claude/gs/
cp "$D/checks/"*.py /tmp/
echo "ok: /home/claude/{common.py,jp,gs}, /tmp/{diag2,chk,anch,row,shot}.py"
