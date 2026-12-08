# GestureVocoder

A real-time, hand-controlled voice pitch shifter using webcam hand landmarks and digital audio processing. Move your thumb and index finger to change the pitch of a microphone signal without touching a physical controller.

## Features

- One-hand webcam tracking using MediaPipe Hands and OpenCV.
- Pinch-to-pitch mapping from −12 to +12 semitones, normalized by hand size.
- Smoothed control updates; pitch returns toward neutral when no hand is detected.
- Live microphone input and headphone output through sounddevice and a NumPy DSP engine.
- On-screen landmarks, pitch value and camera-only diagnostic mode.

## Architecture

```text
Webcam → MediaPipe landmarks → normalized pinch distance → smoothed pitch state
                                                              ↓
Microphone → audio callback → crossfaded delay pitch shift → headphone output
```

## Installation (Windows)

Use 64-bit Python 3.11 or 3.12. A clean virtual environment avoids conflicts with MediaPipe versions that no longer expose the legacy Hands API.

```powershell
py -3.12 -m venv .venv
.venv\Scripts\python.exe -m pip install --upgrade pip
.venv\Scripts\python.exe -m pip install -r requirements.txt
```

## Run

Test the webcam first:

```powershell
.venv\Scripts\python.exe main.py --camera-only
```

Connect headphones, turn the volume down and then run the live audio application:

```powershell
.venv\Scripts\python.exe main.py
```

Pinch your thumb and index finger together for lower pitch, spread them apart for higher pitch. Press ESC or Q to exit. Use headphones to avoid feedback.

If the wrong microphone or speakers are selected, list audio devices and supply their numeric indexes:

```powershell
.venv\Scripts\python.exe main.py --list-devices
.venv\Scripts\python.exe main.py --input-device 1 --output-device 3
```

The device indexes above are examples; choose the ones displayed on your computer. Try `--sample-rate 48000` or `--blocksize 2048` if your hardware requires it. Camera permissions, audio permissions and compatible duplex devices are required. On Linux, install the system PortAudio library if needed.

## Project files

| File | Purpose |
| --- | --- |
| `main.py` | Entry point and diagnostic options |
| `camera.py` | Webcam, landmark detection and overlay |
| `audio.py` | Live pitch-shifting engine |
| `shared.py` | Gesture mapping and thread-safe shared state |
| `requirements.txt` | Python dependencies |
| `tests/` | Gesture and audio processing tests |

Run tests: `.venv\Scripts\python.exe -m unittest discover -s tests -v`.

## Scope

The name GestureVocoder refers to the earlier project concept. This implementation is a gesture-controlled pitch shifter, not a traditional multi-band vocoder. It does not generate MIDI or OSC messages. The DSP engine uses two crossfaded variable-delay read heads with linear interpolation; it can introduce modulation artifacts and is not studio-grade. Processing latency and tracking quality depend on the computer and audio devices. Webcam and microphone streams are processed locally and are not saved by the app.

This is a reconstructed version of the earlier project, not an exact recovery of the original source. The gesture mapping and offline audio processing have automated tests; end-to-end live camera and audio operation still requires testing on compatible hardware.
