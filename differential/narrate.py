"""Voice-over with Piper (open source). Writes voice.wav and timeline.json."""
import json, wave, subprocess, sys
from piper import PiperVoice
from scenes import LINES

VOICE = "en_US-ljspeech-medium"
subprocess.run([sys.executable, "-m", "piper.download_voices", VOICE], check=True)
voice = PiperVoice.load(VOICE + ".onnx")
timeline, audio, t, params = [], b"", 0.0, None
for n, line in enumerate(LINES):
    with wave.open(f"line{n}.wav", "wb") as w:
        voice.synthesize_wav(line, w)
    with wave.open(f"line{n}.wav") as r:
        params = r.getparams()
        data = r.readframes(r.getnframes())
    gap = b"\0" * (int(0.7 * params.framerate) * params.sampwidth * params.nchannels)
    seconds = len(data + gap) / (params.framerate * params.sampwidth * params.nchannels)
    timeline.append((t, t + seconds))
    t += seconds
    audio += data + gap
with wave.open("voice.wav", "wb") as w:
    w.setparams(params)
    w.writeframes(audio)
json.dump(timeline, open("timeline.json", "w"))
print("duration", round(t, 1), "s")
