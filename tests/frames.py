"""Summarise two-output redraw bursts. Keep first paint of each 5 ms cluster."""
from pathlib import Path
from statistics import median,quantiles
import sys,re
root=Path(sys.argv[1])
frames=[]
for row in (root/'log').read_text(errors='replace').splitlines():
    if 'LIUFRAMES ' in row:
        frames.extend(map(int,row.split('LIUFRAMES ')[1].strip().split(',')))
for row in (root/'bench').read_text().splitlines():
    if '-redraw ' not in row: continue
    label,t,duration,*_=row.split()
    burst=[]
    for f in frames:
        if float(t)<=f/1e6<=float(t)+float(duration) and (not burst or f-burst[-1]>=5000):
            burst.append(f)
    delta=[round((b-a)/1000,3) for a,b in zip(burst,burst[1:])]
    print(label,'samples',len(delta),'p50_ms',round(median(delta),2),'p95_ms',round(quantiles(delta,n=100,method='inclusive')[94],2))
