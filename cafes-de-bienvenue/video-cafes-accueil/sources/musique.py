# Petite boucle originale synthétisée (libre de droits) : marimba doux + basse
import numpy as np,wave,sys
sr=44100;D=float(sys.argv[1]);x=np.zeros(int(sr*(D+3)));beat=60/104
def note(t,m,v,dec):
    f=440*2**((m-69)/12);n=int(sr*dec*4);k=np.arange(n)/sr;s=(np.sin(2*np.pi*f*k)+.35*np.sin(4*np.pi*f*k)*np.exp(-k*9)+.12*np.sin(8*np.pi*f*k)*np.exp(-k*18))*np.exp(-k/dec)*np.minimum(1,k/.004);i=int(t*sr)
    if i<len(x):e=min(len(x),i+n);x[i:e]+=v*s[:e-i]
ch=[(48,[64,67,72,76]),(45,[64,69,72,76]),(41,[65,69,72,77]),(43,[62,67,71,74])];pat=[0,2,1,3,2,1,3,2]
t=0;b=0
while t<D:
    r,c=ch[b%4]
    for i,p in enumerate(pat):
        note(t+i*beat/2,c[p],.16 if i%2 else .22,.35)
    note(t,r,.3,.5);note(t+2*beat,r+7,.2,.4);t+=4*beat;b+=1
x=x[:int(sr*D)];n=len(x);f=np.ones(n);k=int(2.5*sr);f[-k:]=np.linspace(1,0,k);x*=f;x=x/abs(x).max()*.5
w=wave.open(sys.argv[2],'wb');w.setparams((1,2,sr,0,'NONE',''));w.writeframes((x*32767).astype('<i2').tobytes())
