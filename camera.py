"""Webcam tracking, gesture extraction and on-screen feedback."""
from shared import pitch_from_hand


def run_camera(state, camera_index=0, audio_stream=None):
    import cv2
    try:
        from mediapipe.python.solutions import hands, drawing_utils
    except ImportError as exc:
        raise RuntimeError('MediaPipe Hands unavailable. Use Python 3.11 or 3.12 and install the pinned requirements in a clean virtual environment.') from exc
    cap = cv2.VideoCapture(camera_index)
    try:
        if not cap.isOpened():
            raise RuntimeError(f'Cannot open camera {camera_index}')
        with hands.Hands(max_num_hands=1, min_detection_confidence=0.6,
                         min_tracking_confidence=0.6) as tracker:
            while True:
                if audio_stream is not None and not audio_stream.active:
                    raise RuntimeError('Audio stream stopped unexpectedly. Check audio device settings.')
                ok, frame = cap.read()
                if not ok:
                    raise RuntimeError('Could not read webcam frame')
                frame = cv2.flip(frame, 1)
                h, w = frame.shape[:2]
                result = tracker.process(cv2.cvtColor(frame, cv2.COLOR_BGR2RGB))
                if result.multi_hand_landmarks:
                    hand = result.multi_hand_landmarks[0]
                    drawing_utils.draw_landmarks(frame, hand, hands.HAND_CONNECTIONS)
                    def point(i):
                        lm = hand.landmark[i]
                        return (lm.x*w, lm.y*h)
                    thumb, index = point(4), point(8)
                    snap = state.update(pitch_from_hand(thumb, index, point(0), point(9)))
                    cv2.line(frame, tuple(map(int, thumb)), tuple(map(int, index)), (255, 210, 60), 3)
                else:
                    snap = state.update(0, tracked=False)
                cv2.rectangle(frame, (0, 0), (w, min(h, 106)), (24, 24, 24), -1)
                cv2.putText(frame, f'GestureVocoder | Pitch: {snap.semitones:+.1f} st', (12, 32),
                            cv2.FONT_HERSHEY_SIMPLEX, 0.7, (100, 235, 180), 2)
                label = 'Pinch / spread thumb and index' if snap.tracked else 'Show one hand to the camera'
                cv2.putText(frame, label, (12, 62), cv2.FONT_HERSHEY_SIMPLEX, 0.55, (240,240,240), 1)
                cv2.putText(frame, 'ESC or Q to quit', (12, 88), cv2.FONT_HERSHEY_SIMPLEX, 0.5, (190,190,190), 1)
                cv2.imshow('GestureVocoder', frame)
                if cv2.waitKey(1) & 0xFF in (27, ord('q')):
                    break
                if cv2.getWindowProperty('GestureVocoder', cv2.WND_PROP_VISIBLE) < 1:
                    break
    finally:
        cap.release()
        cv2.destroyAllWindows()
