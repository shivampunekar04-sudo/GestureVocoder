"""Thread-safe gesture state and camera-independent gesture mapping."""
from dataclasses import dataclass
from math import hypot, isfinite
from threading import Lock


def pitch_from_hand(thumb, index, wrist, middle_mcp, limit=12.0):
    """Map normalized pinch distance to -limit..+limit semitones."""
    if not isfinite(limit) or limit <= 0:
        raise ValueError('limit must be positive and finite')
    scale = hypot(middle_mcp[0]-wrist[0], middle_mcp[1]-wrist[1])
    distance = hypot(thumb[0]-index[0], thumb[1]-index[1])
    if not isfinite(scale) or not isfinite(distance) or scale < 1e-6:
        return 0.0
    fraction = min(1.0, max(0.0, (distance / scale - 0.15) / 1.25))
    return (2 * fraction - 1) * limit


@dataclass(frozen=True)
class Snapshot:
    semitones: float = 0.0
    tracked: bool = False


class GestureState:
    def __init__(self, smoothing=0.25):
        if not 0 < smoothing <= 1:
            raise ValueError('smoothing must be in (0, 1]')
        self._alpha = smoothing
        self._lock = Lock()
        self._value = Snapshot()

    def update(self, semitones, tracked=True):
        if not isfinite(semitones):
            raise ValueError('pitch must be finite')
        with self._lock:
            prev = self._value
            target = max(-12.0, min(12.0, semitones)) if tracked else 0.0
            value = prev.semitones + self._alpha * (target - prev.semitones)
            self._value = Snapshot(value, tracked)
            return self._value

    def read(self):
        with self._lock:
            return self._value
