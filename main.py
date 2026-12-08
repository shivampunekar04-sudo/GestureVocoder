"""Run GestureVocoder with optional camera-only and audio-device diagnostics."""
import argparse
from shared import GestureState


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--camera', type=int, default=0)
    parser.add_argument('--input-device', type=int)
    parser.add_argument('--output-device', type=int)
    parser.add_argument('--sample-rate', type=int, default=44100)
    parser.add_argument('--blocksize', type=int, default=1024)
    parser.add_argument('--camera-only', action='store_true')
    parser.add_argument('--list-devices', action='store_true')
    args = parser.parse_args()
    if args.list_devices:
        import sounddevice as sd
        print(sd.query_devices())
        return
    from camera import run_camera
    state = GestureState()
    if args.camera_only:
        run_camera(state, args.camera)
        return
    from audio import open_stream
    print('Use headphones at low volume to prevent acoustic feedback. ESC or Q quits.')
    with open_stream(state, args.sample_rate, args.blocksize,
                     args.input_device, args.output_device) as stream:
        run_camera(state, args.camera, stream)


if __name__ == '__main__':
    try:
        main()
    except (RuntimeError, ImportError, OSError, ValueError) as exc:
        raise SystemExit(f'GestureVocoder: {exc}') from exc
