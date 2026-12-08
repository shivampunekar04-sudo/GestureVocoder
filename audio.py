"""Live mono audio processing; device access is deferred until startup."""
import numpy as np
from math import sin, pi, isfinite


class PitchProcessor:
    """Two crossfaded variable-delay read heads for streaming pitch shifting."""
    def __init__(self, sample_rate=44100):
        if sample_rate <= 0:
            raise ValueError('sample rate must be positive')
        self.sample_rate = sample_rate
        self.window = max(32, round(sample_rate * 0.045))
        self.buffer = np.zeros(self.window + 8, dtype=np.float32)
        self.write = 0
        self.phase = 0.5

    def process(self, samples, semitones):
        data = np.asarray(samples, dtype=np.float32)
        if data.ndim != 1:
            raise ValueError('Expected mono audio')
        if not isfinite(semitones):
            raise ValueError('pitch must be finite')
        ratio = 2 ** (max(-12, min(12, semitones)) / 12)
        step = (1 - ratio) / self.window
        buf, size = self.buffer, len(self.buffer)
        write, phase = self.write, self.phase
        out = np.empty_like(data)
        for i, sample in enumerate(data):
            buf[write] = sample
            other = (phase + 0.5) % 1.0
            weight = sin(pi * phase) ** 2
            pos1 = (write - 2 - phase * self.window) % size
            pos2 = (write - 2 - other * self.window) % size
            i1, i2 = int(pos1), int(pos2)
            f1, f2 = pos1 - i1, pos2 - i2
            v1 = (1 - f1) * buf[i1] + f1 * buf[(i1 + 1) % size]
            v2 = (1 - f2) * buf[i2] + f2 * buf[(i2 + 1) % size]
            out[i] = weight * v1 + (1 - weight) * v2
            write = (write + 1) % size
            phase = (phase + step) % 1.0
        self.write, self.phase = write, phase
        return np.clip(out, -1, 1)


def open_stream(state, sample_rate=44100, blocksize=1024, input_device=None, output_device=None):
    import sounddevice as sd
    processor = PitchProcessor(sample_rate)
    def callback(indata, outdata, frames, time_info, status):
        try:
            outdata[:, 0] = processor.process(indata[:, 0], state.read().semitones) * 0.7
        except Exception as exc:
            outdata.fill(0)
            raise sd.CallbackAbort from exc
    return sd.Stream(samplerate=sample_rate, blocksize=blocksize, channels=1,
                     dtype='float32', device=(input_device, output_device), callback=callback)
