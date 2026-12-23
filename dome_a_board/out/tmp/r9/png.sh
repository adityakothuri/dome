#!/bin/sh
# usage: png.sh file.svg  -> square-padded PNG in the scratchpad r9 folder (qlmanage crops to a square otherwise)
S=/private/tmp/claude-501/-Users-sandhyakothuri-dome-dome-a-board/3e789716-f053-4818-8744-5d0879fddf31/scratchpad/r9
mkdir -p $S
b=$(basename "$1" .svg)
/Users/sandhyakothuri/dome-a-pcb/.venv/bin/python - "$1" "$S/$b.svg" <<'P'
import re,sys
s=open(sys.argv[1]).read()
m=re.search(r'<svg[^>]*>',s); h=m.group(0)
w=float(re.search(r'viewBox="0 0 ([0-9.]+) ([0-9.]+)"',h).group(1))
h2=re.sub(r'viewBox="0 0 [0-9.]+ [0-9.]+"','viewBox="0 0 %g %g"'%(w,w),h)
h2=re.sub(r' height="[0-9.]+"',' height="%g"'%w,h2)
open(sys.argv[2],'w').write(s.replace(h,h2,1))
P
qlmanage -t -s 2000 -o $S $S/$b.svg >/dev/null 2>&1
echo $S/$b.svg.png
