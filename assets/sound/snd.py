import numpy as np,wave,sys
R=44100;GS=int(sys.argv[1]);RI=.95;D=3+GS+.3+RI*6+.5+3.4;N=int(D*R)
rng=np.random.default_rng(71)
def add(b,t,s):
    i=int(t*R);n=min(len(s),N-i);b[i:i+n]+=s[:n]
def tick(f,a):
    t=np.arange(int(.05*R))/R;return a*np.exp(-t*140)*(np.sin(2*np.pi*f*t)+.5*np.sin(2*np.pi*f*2.7*t))
def bell(f,a,d=1.3):
    t=np.arange(int(d*R))/R;return a*sum(k*np.sin(2*np.pi*f*m*t)*np.exp(-t*q) for m,k,q in((1,1,3.5),(2.0,.4,5),(3.01,.18,8)))*np.minimum(1,t*400)
def whoosh(d,a):
    n=int(d*R);x=np.convolve(rng.normal(size=n),np.ones(24)/24,'same');return a*x*np.sin(np.linspace(0,np.pi,n))**2
def pluck(f,a,d=.7):
    t=np.arange(int(d*R))/R;return a*np.exp(-t*6)*(np.sin(2*np.pi*f*t)+.35*np.sin(4*np.pi*f*t))*np.minimum(1,t*300)
m=lambda n:440*2**((n-69)/12)
LEAD=sys.argv[2] if len(sys.argv)>2 else 'muted-trumpet'
J=np.load(f'jingle/{LEAD}.npy');T=np.load(f'jingle/{LEAD}-tag.npy')
for e in range(3):
    b=np.zeros(N)
    if e==0:add(b,.35,bell(1900,.10,1.0))
    pat=[45,52,57,56,55,52,51,50];st=.5
    for i in range(int(GS/st)):
        t=3+i*st;g=.45 if i<2 else 1
        add(b,t,pluck(m(pat[i%8]),.13*g))
        if i%8==3:add(b,t+.25,pluck(m(69),.045,.4))
        if i%8==7:add(b,t+.25,pluck(m(72),.045,.4))
    H=10 if GS>25 else 5
    for i in range(GS):add(b,3+i,tick(1500 if i%2 else 1900,.16 if i<GS-H else .34))
    for i in range(H):add(b,3+GS-H+.5+i,tick(1700,.24))
    add(b,3+GS,bell(m(57),.3,1.6))
    for i,n in enumerate([69,71,72,76,77,81]):add(b,3+GS+.3+RI*i+.33,bell(m(n),.2))
    o=np.repeat(b[:,None],2,1)*.85
    for a,t in((J,0),(T,3+GS+.3+RI*6+.45)):
        i=int(t*R);n=min(len(a),N-i);o[i:i+n]+=a[:n]*.62
    o[-int(.4*R):]*=np.linspace(1,0,int(.4*R))[:,None]
    pk=np.abs(o).max();o*=.84/pk;print(e,'peak before',round(float(pk),2))
    with wave.open(f's{e}_{GS}.wav','wb') as w:w.setnchannels(2);w.setsampwidth(2);w.setframerate(R);w.writeframes((o*32767).astype('<i2').tobytes())
