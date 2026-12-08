import unittest
from shared import GestureState, pitch_from_hand


class GestureTests(unittest.TestCase):
    def test_closed_pinch(self):
        self.assertEqual(pitch_from_hand((0,0),(0,0),(0,0),(0,1)), -12)

    def test_open_pinch(self):
        self.assertEqual(pitch_from_hand((0,0),(2,0),(0,0),(0,1)), 12)

    def test_scale_invariance(self):
        self.assertAlmostEqual(pitch_from_hand((0,0),(.7,0),(0,0),(0,1)),
                               pitch_from_hand((0,0),(7,0),(0,0),(0,10)))

    def test_invalid_landmarks(self):
        self.assertEqual(pitch_from_hand((0,0),(2,0),(0,0),(0,0)), 0)

    def test_smoothing(self):
        state = GestureState(.25)
        self.assertEqual(state.update(12).semitones, 3)
        self.assertEqual(state.update(0, False).semitones, 2.25)
        self.assertFalse(state.read().tracked)

    def test_clamp(self):
        self.assertEqual(GestureState(1).update(100).semitones, 12)
