#!/bin/sh
# In-game screenshots: sh tools/shots.sh [--night=N] room1 room2 ...  -> scratchpad/shots.png (2 per row, half size)
G="/c/Users/tukil/AppData/Local/Microsoft/WinGet/Packages/GodotEngine.GodotEngine_Microsoft.Winget.Source_8wekyb3d8bbwe/Godot_v4.7.2-stable_win64_console.exe"
SP="C:/Users/tukil/AppData/Local/Temp/claude/s/014360821942/scratchpad"
EXTRA=""; case "$1" in --*) EXTRA="$1"; shift;; esac
"$G" --headless --path . --import >/dev/null 2>&1
for rm in "$@"; do rm -f "$SP"/mv_*.png; "$G" --path . --write-movie "$SP/mv_.png" --quit-after 4 -- --room=$rm $EXTRA >/dev/null 2>&1; cp "$(ls "$SP"/mv_*.png | tail -1)" "$SP/g_$rm.png"; done
python -c "
import sys; from PIL import Image
ims=[Image.open(r'$SP/g_'+r+'.png').convert('RGB').resize((640,360)) for r in sys.argv[1:]]
s=Image.new('RGB',(1280,360*((len(ims)+1)//2)))
for i,im in enumerate(ims): s.paste(im,((i%2)*640,(i//2)*360))
s.save(r'$SP/shots.png')" "$@"
echo "$SP/shots.png"
