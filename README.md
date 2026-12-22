# Hand Sentinel: Computer Vision Engine ✋🤖

<p align="left">
  <img src="https://img.shields.io/badge/Python-3776AB?style=for-the-badge&logo=python&logoColor=white" />
  <img src="https://img.shields.io/badge/OpenCV-5C3EE8?style=for-the-badge&logo=opencv&logoColor=white" />
  <img src="https://img.shields.io/badge/MediaPipe-00C0A8?style=for-the-badge&logo=google&logoColor=white" />
  <img src="https://img.shields.io/badge/Pygame-Audio-FF6F00?style=for-the-badge" />
</p>

**Hand Sentinel** is a real-time computer vision engine written in Python. It uses Google's **MediaPipe Hands** neural network to track 21 landmarks on each hand (up to 2 hands, 42 points) from an ordinary webcam. A geometric gesture classifier reads those points and, when it recognizes the "Scuba" pose, shows a green-screen video overlay with audio, without touching the keyboard or mouse.

## ✨ Key features

* **Two-hand tracking:** 21 points per hand, both hands at once, with MediaPipe's pretrained neural network.
* **Rotation-invariant finger detection:** a finger counts as open when its tip is farther from the wrist than its middle joint, so detection works with tilted or horizontal hands, palm or back, and with either hand.
* **Gesture-triggered media:** the recognized pose starts a *chroma key* video (at its original FPS) and a looping sound; both stop when the pose ends.
* **Stable activation:** a short, time-based grace period keeps the effect from flickering if tracking is lost for a moment.
* **Low latency:** the camera is read on a background thread into a 2-frame buffer, so the most recent frame is always processed.
* **Extensible gestures:** new gestures inherit from `BaseGesture` and are added to the `GestureRegistry`.
* **Centralized configuration:** thresholds, paths and interface sizes live in `config/settings.py`.

## ⚙️ How it works

```text
Webcam ──► capture thread ──► FrameBuffer (2 frames)
                                        │
                                        ▼
             HandSentinelDetector (MediaPipe Hands, 21 points/hand)
                                        │
                                        ▼
             GestureRegistry ──► ScubaCatGesture (geometric rules)
                                        │ combo active?
                                        ▼
             HandSentinelUI ──► video overlay + audio + HUD (FPS, status)
```

1. **Capture:** a background thread reads the camera, mirrors the image and stores it in a small thread-safe buffer.
2. **Detection:** MediaPipe returns the landmarks of each detected hand, converted to pixel coordinates.
3. **Classification:** each registered gesture evaluates the points and returns `True`/`False`.
4. **Rendering:** the interface draws the HUD and, while the combo is active, overlays the video and plays the audio.

## 🗂️ Project structure

```text
hand-sentinel/
├── assets/
│   ├── Scuba_Cat.mp4        # Green-screen video
│   └── audio.mp3            # Sound played while the combo is active
├── config/
│   └── settings.py          # DetectorConfig, GestureConfig and UIConfig
├── core/
│   ├── detector.py          # Wrapper around MediaPipe hand tracking
│   └── gesture_registry.py  # BaseGesture, ScubaCatGesture and GestureRegistry
├── ui/
│   └── display.py           # Chroma key video, audio and HUD
├── utils/
│   ├── fps_counter.py       # FPS counter with moving average
│   └── frame_buffer.py      # Thread-safe buffer that keeps only the latest frames
├── main.py                  # Entry point and main loop
└── requirements.txt
```

## 🛠 Tech stack

* **Language:** Python 3.9 – 3.12 (MediaPipe 0.10.21 does not support newer versions)
* **Computer vision:** OpenCV
* **Hand tracking (neural network):** MediaPipe Hands
* **Gesture classification:** geometric rules over the hand landmarks
* **Audio:** Pygame mixer
* **Math / arrays:** NumPy

## 🚀 Installation and setup

1. Clone the repository:

```bash
git clone https://github.com/jp-software-dev/hand-sentinel.git
```

2. Enter the project folder:

```bash
cd hand-sentinel
```

3. (Recommended) Create and activate a virtual environment. On Windows:

```bash
py -3.12 -m venv venv
```

```bash
venv\Scripts\activate
```

On Linux/macOS use `python3.12 -m venv venv` and `source venv/bin/activate`. You can replace `3.12` with another supported version you have installed.

4. Install the dependencies:

```bash
pip install -r requirements.txt
```

5. Run the engine from the project folder:

```bash
python main.py
```

## 🎮 Usage: the "Scuba" gesture

With the camera on, Hand Sentinel draws your hand landmarks in real time. The combo is detected when **all** of these are true:

* **Both hands** are fully visible in the image.
* The hands are **separated** by at least 15% of the image width.
* At least **one hand is in the upper part of the image** (top 55%, at face height).
* **One hand is closed** (0–1 fingers open) and **the other is open** (4–5 fingers open).

A natural way to do it: close your fist in front of your mouth (the "regulator") and raise your other hand open, like a diver. The detector does not track your face, so only the conditions above matter.

While the combo is active, the Scuba Cat video appears in the top right corner, the audio loops and the HUD shows `COMBO DETECTED`. The effect stays for 0.7 s after you break the pose to avoid flickering.

On-screen text and console messages are in English.

### Controls

* Press **`q`** or close the window to quit.

## 🔧 Configuration

All adjustable values are in [`config/settings.py`](config/settings.py):

| Parameter | Default | Description |
| --- | --- | --- |
| `DetectorConfig.max_hands` | `2` | Maximum number of tracked hands |
| `DetectorConfig.detection_confidence` | `0.5` | Minimum confidence to detect a hand |
| `DetectorConfig.tracking_confidence` | `0.5` | Minimum confidence to keep tracking a hand |
| `GestureConfig.combo_grace_seconds` | `0.7` | Seconds the combo stays active after the pose breaks |
| `GestureConfig.min_hand_separation_ratio` | `0.15` | Minimum distance between hands (ratio of the width) |
| `GestureConfig.face_zone_ratio` | `0.55` | Upper part of the image treated as the face zone |
| `GestureConfig.max_fingers_closed` | `1` | Maximum open fingers on the "closed" hand |
| `GestureConfig.min_fingers_open` | `4` | Minimum open fingers on the "open" hand |
| `UIConfig.video_path` / `audio_path` | `assets/...` | Media files for the effect |
| `UIConfig.cat_overlay_size` | `(180, 180)` | Box the video is fitted into (aspect ratio is kept) |
| `UIConfig.window_name` | `Hand Sentinel - Scuba Mode` | Window title |
| `UIConfig.fps_history_size` | `30` | Frames averaged for the FPS counter |

## 🧩 Adding a gesture

1. Create a class in `core/gesture_registry.py` that inherits from `BaseGesture` and implements `detect(all_hands, width, height) -> bool`.
2. Register it in `main.py`:

```python
registry.register("my_gesture", MyGesture())
```

3. Read its state from the dictionary returned by `registry.detect_all(...)`.

## 🩺 Troubleshooting

* **`Could not open the camera.`** Another application may be using the camera, or your operating system's privacy settings may be blocking access.
* **`Overlay video not found or empty`** Check that `assets/Scuba_Cat.mp4` exists and run the program from the project folder. The name is case sensitive on Linux/macOS.
* **`Audio not found`** Check that `assets/audio.mp3` exists and run the program from the project folder.
* **`No frame received from the camera`** The camera stalled for a moment; the app retries and only closes after several consecutive failures.
* **`pip` cannot find `mediapipe==0.10.21`** Your Python version is too new. Create the virtual environment with Python 3.12.

## 🔗 Related project

Hand Sentinel applies hand-written geometric rules to MediaPipe landmarks. For a learning-based approach on the same landmarks, see [**NeuralSign-LSM**](https://github.com/jp-software-dev/neural-sign-lsm), which trains a neural network to translate the Mexican Sign Language alphabet into text and speech.

## 👤 Author

Juan Pablo Mercado Arizmendi
