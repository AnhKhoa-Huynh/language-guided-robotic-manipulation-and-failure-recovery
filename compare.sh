#!/bin/sh
set -eu
ffmpeg -loglevel error -y -i media/stale.mp4 -i media/replan.mp4 -filter_complex "[0:v]drawtext=text='Fixed plan':x=28:y=28:fontsize=27:fontcolor=white,tpad=stop_mode=clone:stop_duration=10[a];[1:v]drawtext=text='Adaptive recovery':x=28:y=28:fontsize=27:fontcolor=white[b];[a][b]hstack=shortest=1" -crf 18 -pix_fmt yuv420p -movflags +faststart media/comparison.mp4
