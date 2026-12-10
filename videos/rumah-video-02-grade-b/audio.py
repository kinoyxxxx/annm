"""Original 90-second fingerstyle cue with synthesized site and weather sounds."""
from pathlib import Path
import numpy as np
from scipy import signal
from scipy.io.wavfile import write

sr=48000
rng=np.random.default_rng(923)
audio=np.zeros((90*sr,2),dtype=np.float32)
def mix(at,wave,pan):
    i=round(sr*at);wave=wave[:len(audio)-i]
    audio[i:i+len(wave),0]+=wave*np.sqrt(1-pan)
    audio[i:i+len(wave),1]+=wave*np.sqrt(pan)
def pluck(at,note,level,pan,position):
    t=np.arange(round(4.5*sr))/sr
    hz=440*2**((note-69)/12)
    shape=np.zeros_like(t)
    for h in range(1,16):
        weight=np.sin(np.pi*position*h)*np.sin(np.pi*.354*h)/h**1.32
        shape+=weight*np.exp(-t*(.80+.29*h))*np.sin(2*np.pi*hz*(h+.000044*h*h)*t+.11*h)
    mix(at,level*shape*(-np.expm1(-t/.005)),pan)
# C major colours move to F for the private rooms and the garden cadence.
voicings=[(50,57,62,64,66,69),(47,54,59,62,66,69),(43,55,59,62,64,67),(45,52,57,61,64,69),
          (50,54,57,62,64,69),(42,54,57,61,66,69),(43,50,55,59,62,67),(45,52,57,62,64,69)]
progress=[0,1,2,3,4,1,6,7,0,5,2,3,1,6,0,3,4,1,2,7,4,6,3,0]
bar=3.72
for j,idx in enumerate(progress):
    chord=tuple(note-2 if j<12 else note+3 for note in voicings[idx])
    pattern=([0,2,3,5,4,2],[0,1,4,3,2,4],[0,2,4,5,3,1],[0,1,3,4,5,3])[j%4]
    for k,(beat,degree) in enumerate(zip([0,.16,.34,.51,.73,.865],pattern)):
        if j==23 and k>3:break
        at=j*bar+beat*bar+rng.uniform(.002,.025)
        pluck(at,chord[degree],(.30 if k==0 else .20)*rng.uniform(.84,1.08),.38+.045*degree,.19+.018*np.sin(j))
    if j in [3,7,15,19]:pluck(j*bar+2.94,chord[4]-2,.106,.59,.21)
direct=audio.copy()
for dt,level in [(.041,.13),(.074,.105),(.123,.073),(.218,.047)]:
    n=round(dt*sr);audio[n:]+=level*direct[:-n,::-1]
del direct
def noise(n,lo,hi):
    sos=signal.butter(2,[lo,hi],btype='bandpass',fs=sr,output='sos')
    return signal.sosfilt(sos,rng.normal(size=n))
t=np.arange(len(audio))/sr
for ch in range(2):
    amp=np.interp(t,[0,21,24,26,76.8,79,86,90],[.004,.0034,.0025,.0009,.0009,.008,.0037,.0016])
    audio[:,ch]+=amp*noise(len(t),630,6500)+.0013*noise(len(t),120,800)
for at in [4.7,5.12,7.83,8.06,10.66,11.,14.09,16.08,16.39,18.6,19.06,23.95,24.21,21.47,22.4,23.65]:
    dt=np.arange(round(.20*sr))/sr
    tap=(np.sin(2*np.pi*173*dt)+.52*np.sin(2*np.pi*701*dt))*np.exp(-dt*66)
    tap+=noise(len(dt),1100,5300)*np.exp(-dt*105)
    mix(at,.034*tap,.29+.40*rng.random())
for at in [1.0,1.26,3.55,21.7,23.0,48.2,50.2,79.6,82.97,87.7]:
    dt=np.arange(round(.17*sr))/sr;fq=rng.uniform(1770,2420)
    chirp=np.sin(2*np.pi*(fq*dt+1520*dt*dt))*np.sin(np.pi*dt/.17)**2
    mix(at,.011*chirp,rng.uniform(.18,.81))
for at in 78.6+np.cumsum(rng.uniform(.32,1.30,24)):
    if at>89:break
    dt=np.arange(round(.09*sr))/sr
    mix(at,.016*np.sin(2*np.pi*(rng.uniform(780,1480)*dt-2400*dt**2))*np.exp(-dt*75),rng.uniform(.2,.8))
audio*=np.minimum(1,t/.14)[:,None]*np.minimum(1,(90-t)/1.08)[:,None]
audio*=.465/np.max(np.abs(audio))
write(Path(__file__).with_name('akustik.wav'),sr,(audio*32767).astype(np.int16))
