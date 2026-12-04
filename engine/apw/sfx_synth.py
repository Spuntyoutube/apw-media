import numpy as np, soundfile as sf
from scipy.signal import butter, sosfilt
SR=48000; rng=np.random.default_rng(7)
def env(n,a,d):
    e=np.ones(n); ai=int(a*SR); e[:ai]=np.linspace(0,1,ai)**2; e[ai:]=np.exp(-np.linspace(0,d,n-ai)); return e
def bp(x,lo,hi): return sosfilt(butter(2,[lo,hi],'band',fs=SR,output='sos'),x)
def lp(x,f): return sosfilt(butter(2,f,'low',fs=SR,output='sos'),x)
def st(x,w=0.0):
    x=x/ (np.abs(x).max()+1e-9); return np.stack([x*(1-w), np.roll(x,int(0.004*SR))*(1+w)*0+x],1)*0.9
def save(n,x): sf.write(f'sfx/{n}.wav', st(x), SR)
# whoosh: noise through a sweeping band, fade in/out
n=int(0.75*SR); t=np.arange(n)/SR; x=rng.standard_normal(n); out=np.zeros(n); B=12
for k in range(B):
    s=slice(k*n//B,(k+1)*n//B); f=300+2600*np.sin(np.pi*(k+0.5)/B)
    out[s]=bp(x,f*0.6,min(f*1.6,20000))[s]
out*=np.sin(np.pi*t/t[-1])**2; save('whoosh',lp(out,6000))
# impact: sub thump + short noise
n=int(1.6*SR); t=np.arange(n)/SR; f=55*np.exp(-t*3)+38; th=np.sin(2*np.pi*np.cumsum(f)/SR)*np.exp(-t*3.2)
nz=lp(rng.standard_normal(n),2500)*np.exp(-t*18)*0.35; save('impact',th+nz)
n=int(1.0*SR); t=np.arange(n)/SR; th=np.sin(2*np.pi*np.cumsum(70*np.exp(-t*4)+50)/SR)*np.exp(-t*5); save('impact_soft',th+lp(rng.standard_normal(n),1800)*np.exp(-t*30)*0.2)
# tick / click
n=int(0.08*SR); t=np.arange(n)/SR; save('tick',bp(rng.standard_normal(n),2000,7000)*np.exp(-t*90))
n=int(0.12*SR); t=np.arange(n)/SR; save('click',np.sin(2*np.pi*1200*t)*np.exp(-t*60)+0.3*bp(rng.standard_normal(n),3000,9000)*np.exp(-t*120))
# swell / riser 2s
n=int(2.0*SR); t=np.arange(n)/SR; x=rng.standard_normal(n); out=np.zeros(n); B=16
for k in range(B):
    s=slice(k*n//B,(k+1)*n//B); f=200+3000*(k/B)**2; out[s]=bp(x,f*0.7,f*1.5+50)[s]
out*=(t/t[-1])**2.2; out[-int(0.05*SR):]*=np.linspace(1,0,int(0.05*SR)); save('riser',out)
# stamp: punchy mid thud
n=int(0.6*SR); t=np.arange(n)/SR; save('stamp',np.sin(2*np.pi*np.cumsum(120*np.exp(-t*20)+80)/SR)*np.exp(-t*9)+lp(rng.standard_normal(n),4000)*np.exp(-t*40)*0.5)
# pop for pins / badges
n=int(0.18*SR); t=np.arange(n)/SR; save('pop',np.sin(2*np.pi*np.cumsum(500+900*t/t[-1])/SR)*np.exp(-t*25))
# data blip
n=int(0.15*SR); t=np.arange(n)/SR; save('blip',np.sin(2*np.pi*1800*t)*np.exp(-t*35)*0.6)
