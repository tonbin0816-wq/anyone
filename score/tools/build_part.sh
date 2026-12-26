#!/bin/bash
# 使い方: tools/build_part.sh <alto1|alto2|tenor|bari>  -> 生成・ビルド・原譜との照合まで
P=$1; W=${W:-/tmp/score_build}; mkdir -p $W
cd /home/user/anyone/score/tools
PART=$P python3 gen_part.py | grep '!!\|elements'
cd /home/user/anyone/score
lilypond -o $W/${P}_std ${P}_std.ly 2>&1 | grep -i 'warn\|error' -A2
cd tools
PART=$P python3 verify_part.py $W/${P}_std.pdf --write-stemfix > $W/${P}_verify.txt 2>&1
if grep -q 'stemfix 書き出し' $W/${P}_verify.txt && ! grep -q 'stemfix 書き出し 0' $W/${P}_verify.txt; then
  PART=$P python3 gen_part.py >/dev/null
  (cd /home/user/anyone/score; lilypond -o $W/${P}_std ${P}_std.ly 2>&1 | grep -i 'warn\|error' -A2)
  PART=$P python3 verify_part.py $W/${P}_std.pdf > $W/${P}_verify.txt 2>&1
fi
grep -v '^  差\|^原譜要素' $W/${P}_verify.txt | cut -c1-260
cd /home/user/anyone/score
lilypond -o $W/$P ${P}.ly 2>&1 | grep -i 'warn\|error' -A2
pdfinfo $W/$P.pdf | grep Pages
