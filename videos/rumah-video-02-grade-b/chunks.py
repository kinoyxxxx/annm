"""Allocate 100 contiguous chunks from measured still render times."""
import json
from pathlib import Path
import numpy as np

def ranges(stills,n=100):
    points=sorted((int(f),t) for path in stills.glob('times-*.json') for f,t in json.loads(path.read_text())['seconds'].items())
    if not points:raise ValueError('Missing measured stills in '+str(stills))
    frames=np.arange(1,2701)
    costs=np.interp(frames,*zip(*points))
    for f in [751,856,976,1156,1291,1471,1621,1816,1996,2191,2341]:
        costs[f-1:f+5]*=2
    acc=np.cumsum(costs)
    ends=[0]+[int(np.searchsorted(acc,acc[-1]*i/n))+1 for i in range(1,n)]+[2700]
    assert len(set(ends))==len(ends)
    return [f'{a+1}-{b}' for a,b in zip(ends,ends[1:])]
