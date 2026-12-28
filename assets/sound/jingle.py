import mido,subprocess,numpy as np,wave
SF='/usr/share/sounds/sf2/FluidR3_GM.sf2';R=44100
B=.335            # seconds per beat (~179 bpm swing)
sw=lambda b:(int(b)+(2/3 if b%1 else 0))*B   # x.5 = swung offbeat
def render(ev,progs,name,vol,pan):
    mf=mido.MidiFile(ticks_per_beat=1000);tr=mido.MidiTrack();mf.tracks.append(tr);tr.append(mido.MetaMessage('set_tempo',tempo=1000000))
    L=[(0,mido.Message('program_change',channel=c,program=p)) for c,p in progs.items()]
    for c in vol:L+=[(0,mido.Message('control_change',channel=c,control=7,value=vol[c])),(0,mido.Message('control_change',channel=c,control=10,value=pan[c])),(0,mido.Message('control_change',channel=c,control=91,value=38))]
    for t,c,n,d,v in ev:L+=[(t+.02,mido.Message('note_on',channel=c,note=n,velocity=v)),(t+.02+d,mido.Message('note_off',channel=c,note=n))]
    land=max(t for t,c,n,d,v in ev if c==0)+.02
    for i in range(30):L.append((land+i*.045,mido.Message('control_change',channel=0,control=11,value=int(127*(1-i/30)**.9*(.8+.2*min(1,i/3))) if i>2 else 118)))
    for i in range(26):L.append((land+.3+i*.04,mido.Message('control_change',channel=0,control=1,value=min(70,i*6))))
    L.append((0,mido.Message('control_change',channel=0,control=11,value=118)))
    L.sort(key=lambda q:(q[0],q[1].type!='note_off'));p=0
    for t,m in L:tk=round(t*1000);tr.append(m.copy(time=tk-p));p=tk
    tr.append(mido.MetaMessage('end_of_track',time=1500));mf.save(name+'.mid')
    subprocess.run(['fluidsynth','-ni','-q','-g','0.6','-r',str(R),'-o','synth.chorus.active=0','-F',name+'.wav',SF,name+'.mid'],check=True)
def tune(lead,short):
    ev=[];L=0;P=1;BS=2;D=9
    N=lambda b,c,n,d,v:ev.append((sw(b),c,n,d*B,v))
    o=0 if not short else -3      # the end tag is the last notes only
    mel=[(0,67,.5,84),(.5,69,.4,92),(1,72,.35,104),(1.5,75,.3,86),(2,76,.8,104),(3,79,.45,96),(3.5,76,.35,84),(4,81,.45,100),(4.5,83,.62,112),(5.5,84,4.2,118)]
    bass=[(0,38,.9,96),(1,41,.9,92),(2,43,.9,98),(3,45,.9,94),(4,47,.6,100),(4.5,47,.5,96),(5.5,36,4,112)]
    chords=[(0.5,[60,64,65,69],.3,70),(2.5,[59,64,65,69],.3,74),(4,[59,65,68,76],.3,80),(5.5,[55,60,64,69,74],3.6,88)]
    drums=[(b,51,.3,66) for b in(0,1,1.5,2,3,3.5)]+[(1,44,.2,70),(3,44,.2,70),(4,38,.2,64),(4.5,38,.2,84),(4,51,.3,70),(5.5,36,.4,100),(5.5,49,3,82),(5.5,38,.2,58)]
    if short:
        s=lambda q,b0=4:[(x-b0,)+tuple(r) for x,*r in q if x>=b0]
        mel,bass,chords,drums=map(s,(mel,bass,chords,drums))
    for b,n,d,v in mel:N(b,L,n,d,v)
    for b,n,d,v in bass:N(b,BS,n,d,v)
    for b,c,d,v in chords:
        for i,n in enumerate(c):ev.append((sw(b)+i*(.012 if d>1 else .003),P,n,d*B,v))
    for b,n,d,v in drums:N(b,D,n,d,v)
    if not short: # small vibraphone sparkle after the landing
        for i,n in enumerate([76,79,81,86]):ev.append((sw(5.5)+.26+i*.085,3,n,1.0,62-i*4))
    return ev
LEADS={'muted-trumpet':(59,104),'clarinet':(71,112),'vibraphone':(11,127)}
for nm,(pr,v) in LEADS.items():
    for short in(0,1):
        f=f"jingle/{nm}{'-tag' if short else ''}"
        render(tune(nm,short),{0:pr,1:0,2:32,3:11},f,{0:v,1:84,2:112,3:88,9:88},{0:64,1:46,2:64,3:86,9:78})
        w=wave.open(f+'.wav');a=np.frombuffer(w.readframes(w.getnframes()),'<i2').reshape(-1,2)/32768
        n=int((3.7 if not short else 2.35)*R);a=np.pad(a,((0,max(0,n-len(a))),(0,0)))[:n].copy();fl=int(.7*R);a[-fl:]*=np.cos(np.linspace(0,np.pi/2,fl))[:,None]
        a*=.82/np.abs(a).max();np.save(f+'.npy',a)
        with wave.open(f+'.wav','wb') as w:w.setnchannels(2);w.setsampwidth(2);w.setframerate(R);w.writeframes((a*32767).astype('<i2').tobytes())
        rms=[round(float(np.sqrt((a[int(i*.25*R):int((i+1)*.25*R)]**2).mean())),3) for i in range(int(n/R/.25))]
        print(nm,short,'len',round(n/R,2),'clipped',int((np.abs(a)>.99).sum()),'rms/quarter-sec',rms)
print('landing at',sw(5.5)+.02,'tag landing',sw(1.5)+.02)
