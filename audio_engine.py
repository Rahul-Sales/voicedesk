"""Local narration processing. All user files handled in a temporary workspace."""
import os,math,hashlib,urllib.request,re,subprocess as sp
from pathlib import Path
import numpy as np
import imageio_ffmpeg
FF=imageio_ffmpeg.get_ffmpeg_exe()
ROOT=Path(__file__).resolve().parent
os.environ.update(HF_HUB_DISABLE_TELEMETRY='1',HF_HUB_DISABLE_SYMLINKS_WARNING='1')
MODELS={'kokoro-v1.0.int8.onnx':'6e742170d309016e5891a994e1ce1559c702a2ccd0075e67ef7157974f6406cb','voices-v1.0.bin':'bca610b8308e8d99f32e6fe4197e7ec01679264efed0cac9140fe9c29f1fbf7d'}
def models(status):
    folder=ROOT/'models';folder.mkdir(exist_ok=True)
    for name,digest in MODELS.items():
        path=folder/name
        if path.exists() and hashlib.file_digest(path.open('rb'),'sha256').hexdigest()==digest:continue
        status('First use • Downloading '+name)
        part=path.with_suffix('.partial')
        url='https://github.com/thewh1teagle/kokoro-onnx/releases/download/model-files-v1.0/'+name
        with urllib.request.urlopen(url,timeout=120) as res,part.open('wb') as f:
            while data:=res.read(524288):
                f.write(data);status('Downloading '+name+' • '+str(f.tell()//1048576)+' MB')
        with part.open('rb') as f:
            if hashlib.file_digest(f,'sha256').hexdigest()!=digest:raise ValueError('Incomplete model download. Retry with internet access.')
        part.replace(path)
    return [str(folder/name) for name in MODELS]
def run(*args,pcm=None):
    p=sp.run([FF,'-loglevel','error','-nostdin','-y',*map(str,args)],input=pcm,stdout=sp.PIPE,stderr=sp.PIPE)
    if p.returncode:raise ValueError('Media conversion failed. Check your file and audio track. '+p.stderr.decode(errors='replace')[-240:])
    return p.stdout
def prepare(folder):
    run('-i',folder/'source','-t','601','-map','0:a:0','-ar',24000,'-ac',1,'-c:a','pcm_s16le',folder/'original.wav')
    x=read(folder)
    if len(x)<7200:raise ValueError('Choose at least 0.3 seconds of speech.')
    if len(x)>600*24000:raise ValueError('Please split this recording into clips of up to 10 minutes.')
    if np.max(abs(x))<.0001:raise ValueError('Audio is silent.')
    return len(x)/24000
def read(folder,rate=24000):
    return np.frombuffer(run('-i',folder/'original.wav','-ar',rate,'-ac',1,'-f','f32le','pipe:1'),'<f4').copy()
def write(folder,x,rate=24000):
    if len(x)<100 or not np.all(np.isfinite(x)) or np.max(abs(x))<.0001:raise ValueError('No usable speech. Try another line.')
    q=np.abs(x);level=float(np.percentile(q,99.8))
    gain=min(.62/max(level,.02),.93/max(q),5.)
    run('-f','f32le','-ar',rate,'-ac',1,'-i','pipe:0','-af','highpass=f=65,equalizer=f=225:t=q:w=1.1:g=1.2,equalizer=f=6800:t=q:w=1.25:g=-1.2,acompressor=threshold=0.22:ratio=1.7:attack=14:release=135:makeup=1.2','-c:a','pcm_s16le',folder/'voice.wav',pcm=(x*gain).astype('<f4').tobytes())
    run('-i',folder/'voice.wav','-c:a','libmp3lame','-b:a','128k',folder/'voice.mp3')
    return len(x)/rate
def polish(folder,depth,status):
    import parselmouth as pm
    from parselmouth.praat import call
    x=read(folder);depth=min(1,max(0,float(depth)/100))
    # Select boundaries at low energy for longer clips, preserving every sample.
    out=[];i=0;rate=24000;voiced=0
    while i<len(x):
        status('Shaping pitch and dynamics • %d%%'%(100*i/len(x)))
        j=len(x)
        if j-i>rate*38:
            bins=x[i+rate*28:i+rate*35].reshape(-1,480)
            j=i+rate*28+int(np.argmin(np.mean(bins**2,axis=1)))*480+240
        y=x[i:j];snd=pm.Sound(y,rate)
        pitch=snd.to_pitch(time_step=.01,pitch_floor=68,pitch_ceiling=460)
        f=pitch.selected_array['frequency'];valid=f>0
        if valid.sum()>8 and depth>0:
            voiced+=int(valid.sum())
            times=pitch.xs()[valid];freq=f[valid];median=np.median(freq)
            manipulation=call(snd,'To Manipulation',.01,68,460)
            tier=call('Create PitchTier','voice',0,len(y)/rate)
            split=np.where(np.diff(times)>.16)[0]+1
            for idx in np.split(np.arange(len(times)),split):
                t=times[idx];span=t[-1]-t[0];phase=(t-t[0])/max(.5,span)
                # Small phrase arch, syllabic variation and a gentle cadence.
                arc=.63*np.sin(math.pi*phase)-.42*phase+.27*np.sin(2*math.pi*1.55*t)
                delta=12*np.log2(freq[idx]/median)
                shift=depth*np.clip(arc+np.clip(delta,-4,4)*.16,-1.25,1.45)
                for a,b in zip(t,freq[idx]*2**(shift/12)):call(tier,'Add point',float(a),float(b))
            call([tier,manipulation],'Replace pitch tier')
            z=call(manipulation,'Get resynthesis (overlap-add)').values[0][:len(y)]
            if len(z)<len(y):z=np.pad(z,(0,len(y)-len(z)))
            t=np.arange(len(z))/rate
            z=z*(1+depth*(.058*np.sin(2*math.pi*.67*t)+.035*np.sin(2*math.pi*2.1*t)))
            # Blend back only at chunk boundaries to avoid splice clicks.
            ramp=np.clip(np.minimum(t,t[-1]-t)/.025,0,1)
            y=z*ramp+y*(1-ramp)
        out.append(y);i=j
    length=write(folder,np.concatenate(out))
    return dict(seconds=length,notice='Pitch variation applied. Original timing retained.' if voiced else 'Tone shaping only. No pitch changes applied.')
def transcript(folder,status):
    from faster_whisper import WhisperModel
    status('Loading English Whisper • First use downloads the model')
    try:m=WhisperModel('base.en',device='cpu',compute_type='int8',local_files_only=True)
    except Exception:m=WhisperModel('base.en',device='cpu',compute_type='int8')
    segments,info=m.transcribe(read(folder,16000),language='en',condition_on_previous_text=False,beam_size=3)
    parts=[]
    for seg in segments:
        status('Transcribing • %.0f / %.0f s'%(seg.end,info.duration));parts.append(seg.text.strip())
    if not parts:raise ValueError('No English speech detected. Paste your script instead.')
    return dict(text=' '.join(parts))
voices=['af_heart','am_michael','af_bella','am_fenrir','bf_emma','bm_george']
def revoice(folder,s,status):
    from kokoro_onnx import Kokoro
    text=s['text'].strip();voice=s['voice']
    if voice not in voices or not 1<=len(text)<=6500:raise ValueError('Choose a voice and enter up to 6,500 characters.')
    pace=min(1.2,max(.8,float(s['pace'])));gap=min(.8,max(.1,float(s['gap'])))
    status('Loading local voice');k=Kokoro(*models(status))
    lines=[]
    for line in re.split(r'\n+|(?<=[.!?])\s+(?=[A-Z0-9])',text):
        line=line.strip()
        while len(line)>230:
            n=line.rfind(' ',0,230)
            if n<1:n=225
            lines.append(line[:n]);line=line[n:].strip()
        if re.search(r'\w',line):lines.append(line)
    if not lines:raise ValueError('Please enter spoken words.')
    samples=[]
    for i,line in enumerate(lines):
        status('Recording phrase %d / %d'%(i+1,len(lines)))
        speed=pace*(.97 if line.endswith('?') else [1,.985,1.015][i%3])
        a,sr=k.create(line,voice=voice,speed=speed,lang='en-gb' if voice[0]=='b' else 'en-us')
        n=min(len(a)//2,110)
        if n:
            a=a.copy();a[:n]*=np.linspace(0,1,n);a[-n:]*=np.linspace(1,0,n)
        samples.extend([a,np.zeros(int(sr*(gap if i<len(lines)-1 else .15)),np.float32)])
    return dict(seconds=write(folder,np.concatenate(samples),sr),notice='New synthetic narration. Check wording, pronunciation and timing.')
