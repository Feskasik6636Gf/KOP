#!/bin/bash
# Рендер обоих роликов в 1280x720, потом post.py увеличит до 1080p
cd "$(dirname "$0")"
export RES=1280x720
mkdir -p out/weights out/cortisol
blender -b h3d/.3d/hero.blend --python weights2.py -- out/weights 1 300 100 > out/weights.log 2>&1
blender -b --factory-startup --python cortisol.py -- out/cortisol 1 300 100 > out/cortisol.log 2>&1
echo DONE
