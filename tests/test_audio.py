import unittest
import numpy as np
from audio import PitchProcessor


class AudioTests(unittest.TestCase):
    def test_stream_shape_and_finite(self):
        rate = 44100
        p = PitchProcessor(rate)
        signal = (.2*np.sin(2*np.pi*440*np.arange(1024*40)/rate)).astype('float32')
        blocks = [p.process(b, 7) for b in np.split(signal, 40)]
        out = np.concatenate(blocks)
        self.assertEqual(out.shape, signal.shape)
        self.assertTrue(np.isfinite(out).all())
        self.assertLessEqual(np.max(np.abs(out)), 1)
        self.assertGreater(np.max(np.abs(out)), .01)

    def test_octave_shift_frequency(self):
        rate = 44100
        signal = (.2*np.sin(2*np.pi*440*np.arange(rate*2)/rate)).astype('float32')
        for st, expected in [(-12,220), (0,440), (12,880)]:
            processor = PitchProcessor(rate)
            out = np.concatenate([processor.process(b, st) for b in np.array_split(signal, 100)])[rate//2:]
            freqs = np.fft.rfftfreq(len(out), 1/rate)
            peak = freqs[np.argmax(abs(np.fft.rfft(out*np.hanning(len(out)))))]
            self.assertLess(abs(peak-expected), 10)

    def test_empty(self):
        self.assertEqual(PitchProcessor().process([], 0).size, 0)

    def test_reject_stereo(self):
        with self.assertRaises(ValueError):
            PitchProcessor().process(np.zeros((2, 10)), 0)
