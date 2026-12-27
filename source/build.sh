#!/bin/bash
set -e
mkdir -p dist/books
cp src/index.html dist/
mkdir -p dist/examples
cp pack/examples/{polarity.html,preview.pdf,powerpoint.zip,plan.docx} dist/examples/
for f in books/*.pdf;do if ! test -e "dist/$f";then ln "$f" "dist/$f";fi;done
mkdir -p dist/课件 dist/教案 dist/data
python tools/extras.py
python tools/lesson_media.py
node tools/build.mjs
node tools/scope.cjs
python tools/database.py
