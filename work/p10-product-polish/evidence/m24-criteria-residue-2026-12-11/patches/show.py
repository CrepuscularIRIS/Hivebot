import sys
from pathlib import Path
f=sys.argv[1]; a=int(sys.argv[2]); b=int(sys.argv[3]); w=int(sys.argv[4]) if len(sys.argv)>4 else 230
L=Path(f).read_text(encoding="utf-8").split("\n")
for n in range(a,min(b,len(L))+1): print(f"{n}: {L[n-1][:w]}")
