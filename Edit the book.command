#!/bin/zsh
# Double-click to edit the Physics 1 book pages in the browser. Close this window to stop.
cd "$(dirname "$0")"
(sleep 1.5; open "http://localhost:8134/") &
exec python3 edit/serve.py 8134
