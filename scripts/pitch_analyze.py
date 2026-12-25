"""Monophonic pitch tracker for the first notes of a melody.
Usage: python pitch_analyze.py <wav> [max_seconds]
Decodes nothing itself: feed a mono WAV (make one with ffmpeg).
Prints a frame pitch track summary and segmented notes (median Hz, note, cents, dur).
"""
import sys, numpy as np, soundfile as sf

def main():
    path = sys.argv[1]
    tmax = float(sys.argv[2]) if len(sys.argv) > 2 else 25.0
    x, sr = sf.read(path)
    if x.ndim > 1:
        x = x.mean(axis=1)
    x = x[: int(tmax * sr)].astype(np.float64)
    # normalize
    if np.max(np.abs(x)) > 0:
        x = x / np.max(np.abs(x))
    frame = int(0.046 * sr)        # ~46 ms
    hop = int(0.010 * sr)          # 10 ms
    fmin, fmax = 70.0, 1400.0
    lag_min = int(sr / fmax); lag_max = int(sr / fmin)
    pitches = []; times = []; rms = []
    win = np.hanning(frame)
    for start in range(0, len(x) - frame, hop):
        seg = x[start:start+frame] * win
        e = np.sqrt(np.mean(seg**2))
        rms.append(e)
        if e < 0.015:
            pitches.append(0.0); times.append(start/sr); continue
        seg = seg - seg.mean()
        ac = np.correlate(seg, seg, 'full')[frame-1:]
        if ac[0] <= 0:
            pitches.append(0.0); times.append(start/sr); continue
        acn = ac / ac[0]
        region = acn[lag_min:lag_max]
        if len(region) == 0:
            pitches.append(0.0); times.append(start/sr); continue
        peak = np.argmax(region) + lag_min
        # parabolic interpolation
        if 1 <= peak < len(acn)-1:
            a,b,c = acn[peak-1], acn[peak], acn[peak+1]
            denom = (a - 2*b + c)
            shift = 0.5*(a-c)/denom if denom != 0 else 0.0
        else:
            shift = 0.0
        f0 = sr/(peak+shift)
        conf = acn[peak]
        pitches.append(f0 if conf > 0.6 else 0.0)
        times.append(start/sr)
    pitches = np.array(pitches); times = np.array(times); rms=np.array(rms)

    def hz2note(f):
        if f <= 0: return ("-", 0.0)
        midi = 69 + 12*np.log2(f/440.0)
        m = int(round(midi)); cents = (midi-m)*100
        names=['C','C#','D','D#','E','F','F#','G','G#','A','A#','B']
        return (f"{names[m%12]}{m//12-1}", cents)

    # segment into notes: contiguous voiced frames with stable pitch
    notes=[]; cur=[]
    def flush():
        if len(cur) >= 4:  # >=40 ms
            fs=np.array([p for p in cur if p>0])
            if len(fs)>=3:
                med=np.median(fs)
                notes.append((med, len(cur)*hop/sr))
    last=0.0
    for p in pitches:
        if p<=0:
            flush(); cur=[]; last=0.0; continue
        if last>0 and abs(1200*np.log2(p/last))>80:  # >80 cents jump = new note
            flush(); cur=[p]
        else:
            cur.append(p)
        last=p
    flush()

    print(f"sr={sr} dur_analyzed={len(x)/sr:.1f}s voiced_frames={(pitches>0).sum()}/{len(pitches)}")
    print("\n# first 25 segmented notes (median Hz, note, cents, dur_s):")
    for i,(f,d) in enumerate(notes[:25]):
        nm,ct=hz2note(f)
        print(f"{i+1:2d}  {f:7.2f}Hz  {nm:4s} {ct:+5.0f}c  {d:.2f}s")
    # also raw voiced pitch track (coarse) for onset inspection
    print("\n# coarse pitch track (every 3rd frame, t:note):")
    out=[]
    for i in range(0,len(pitches),3):
        if pitches[i]>0:
            nm,_=hz2note(pitches[i]); out.append(f"{times[i]:.2f}:{nm}")
    print(" ".join(out[:120]))

if __name__=='__main__':
    main()
