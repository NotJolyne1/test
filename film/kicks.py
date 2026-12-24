import numpy as np, soundfile as sf, json, sys
from scipy.signal import butter,sosfiltfilt,find_peaks
y,sr=sf.read(sys.argv[1]); y=y.mean(1)
def env(lo,hi,w): 
    e=np.abs(sosfiltfilt(butter(4,[lo,hi],'band',fs=sr,output='sos'),y)); n=int(sr*w); return np.convolve(e,np.ones(n)/n,'same')
e=env(150,420,.02); t=np.arange(len(y))/sr; B=60/165
m=(t>40.6)&(t<76.4); pk,_=find_peaks(e[m],height=np.percentile(e[m],96.5),distance=int(.2*sr)); k=t[m][pk]
print([(round(x,2),round(x/B,2),round(float(e[m][p]),3)) for x,p in zip(k,pk)])
# master envelopes at 240 Hz for audio-reactive motion
def ds(e,p): r=np.interp(np.arange(0,78.7,1/240),t,e); return (r/np.percentile(r,p)).clip(0,1.5)
lo,mi,hi=ds(env(35,110,.03),99),ds(env(300,2500,.02),99.5),ds(env(5000,14000,.012),99.5)
np.save('audio_env.npy',np.stack([lo,mi,hi]).astype('f4')); h=env(5000,14000,.012); m=t<18; pk,_=find_peaks(h[m],height=np.percentile(h[m],93),distance=int(.25*sr)); print('intro hits',[(round(x,2),round(x/B,2)) for x in t[m][pk]])
