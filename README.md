# Hand Sentinel: Computer Vision Engine ✋🤖

<p align="left">
  <img src="https://img.shields.io/badge/Python-3776AB?style=for-the-badge&logo=python&logoColor=white" />
  <img src="https://img.shields.io/badge/OpenCV-5C3EE8?style=for-the-badge&logo=opencv&logoColor=white" />
  <img src="https://img.shields.io/badge/MediaPipe-00C0A8?style=for-the-badge&logo=google&logoColor=white" />
  <img src="https://img.shields.io/badge/Pygame-Audio-FF6F00?style=for-the-badge" />
</p>

**Hand Sentinel** is a real-time computer vision engine written in Python. It uses Google's **MediaPipe Hands** neural network to track 21 landmarks on each hand (up to 2 hands, 42 points) with an ordinary webcam. A geometric gesture classifier reads those landmarks and, when it recognizes the "Scuba" pose, it shows an overlaid green-screen video with audio, without touching the keyboard or the mouse.

## ✨ Key features

* **Two-hand tracking:** 21 landmarks per hand, both at once, with MediaPipe's pretrained neural network.
* **Rotation-independent finger detection:** a finger counts as open when its tip is farther from the wrist than its middle joint, so it works with tilted or horizontal hands, palm or back of the hand, and with either hand.
* **Gesture-triggered multimedia:** the recognized pose starts a *chroma key* video (at its original FPS) and a looping sound; both stop when the pose ends.
* **Stable activation:** a short grace period keeps the effect from flickering if tracking is lost for a moment.
* **Low latency:** the camera is read in a background thread into a 2-frame buffer, so the most recent frame is always the one processed.
* **Extensible gestures:** new gestures inherit from `BaseGesture` and are added to `GestureRegistry`.
* **Centralized configuration:** thresholds, paths and interface sizes live in `config/settings.py`.

## ⚙️ How it works

```text
Camera ──► capture thread ──► FrameBuffer (2 frames)
                                        │
                                        ▼
             HandSentinelDetector (MediaPipe Hands, 21 landmarks/hand)
                                        │
                                        ▼
             GestureRegistry ──► ScubaCatGesture (geometric rules)
                                        │ combo active?
                                        ▼
             HandSentinelUI ──► overlaid video + audio + HUD (FPS, status)
```

1. **Capture:** a background thread reads the camera, mirrors the image and stores it in a small thread-safe buffer.
2. **Detection:** MediaPipe returns the landmarks of each detected hand, converted to pixel coordinates.
3. **Classification:** every registered gesture evaluates the landmarks and returns `True`/`False`.
4. **Drawing:** the interface paints the HUD and, while the combo is active, overlays the video and plays the audio.

## 🗂️ Project structure

```text
hand-sentinel/
├── assets/
│   ├── Scuba_Cat.mp4        # Green-screen video
│   └── audio.mp3            # Sound while the combo is active
├── config/
│   └── settings.py          # DetectorConfig, GestureConfig and UIConfig
├── core/
│   ├── detector.py          # Wrapper around MediaPipe hand tracking
│   └── gesture_registry.py  # BaseGesture, ScubaCatGesture and GestureRegistry
├── ui/
│   └── display.py           # Chroma key video, audio and HUD
├── utils/
│   ├── fps_counter.py       # FPS counter with moving average
│   └── frame_buffer.py      # Thread-safe buffer with the latest frames
├── main.py                  # Entry point and main loop
└── requirements.txt
```

## 🛠 Tech stack

* **Language:** Python 3.9 – 3.12 (MediaPipe 0.10.21 does not support newer versions)
* **Computer vision:** OpenCV
* **Hand tracking (neural network):** MediaPipe Hands
* **Gesture classification:** geometric rules over the hand landmarks
* **Audio:** Pygame mixer
* **Math and arrays:** NumPy

## 🚀 Installation and initial setup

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

On Linux or macOS use `python3.12 -m venv venv` and `source venv/bin/activate`. You can replace `3.12` with another compatible version you have installed.

4. Install the dependencies:

```bash
pip install -r requirements.txt
```

5. Run the engine from the project folder:

```bash
python main.py
```

## 🎮 Usage: the "Scuba" gesture

With the camera on, Hand Sentinel draws your hand landmarks in real time. The combo is detected when **all** of the following are true:

* **Both hands** are fully visible in the image.
* The hands are **apart** by at least 15% of the image width.
* At least **one hand is in the upper part** (top 55%, at face height).
* **One hand is closed** (0 to 1 open fingers) and **the other open** (4 to 5 open fingers).

A natural way to do it: make a fist in front of your mouth (the "regulator") and raise the other hand open, like a diver. The detector does not track your face, so only the conditions above matter.

While the combo is active, the Scuba Cat video appears at the top right, the audio loops and the HUD shows `COMBO DETECTED`. The effect lasts 0.7 s after the pose is released to avoid flickering.

On-screen text and console messages are in English.

### Controls

* Press **`q`** or close the window to quit.

## 🔧 Configuration

All adjustable values are in [`config/settings.py`](config/settings.py):

| Parameter | Default | Description |
| --- | --- | --- |
| `DetectorConfig.max_hands` | `2` | Maximum number of hands tracked |
| `DetectorConfig.detection_confidence` | `0.5` | Minimum confidence to detect a hand |
| `DetectorConfig.tracking_confidence` | `0.5` | Minimum confidence to keep tracking a hand |
| `GestureConfig.combo_grace_seconds` | `0.7` | Seconds the combo stays active after the pose breaks |
| `GestureConfig.min_hand_separation_ratio` | `0.15` | Minimum distance between hands (fraction of the width) |
| `GestureConfig.face_zone_ratio` | `0.55` | Top part of the image considered the face zone |
| `GestureConfig.max_fingers_closed` | `1` | Maximum open fingers on the "closed" hand |
| `GestureConfig.min_fingers_open` | `4` | Minimum open fingers on the "open" hand |
| `UIConfig.video_path` / `audio_path` | `assets/...` | Media files for the effect |
| `UIConfig.cat_overlay_size` | `(180, 180)` | Box the video is fitted into (keeps the aspect ratio) |
| `UIConfig.window_name` | `Hand Sentinel - Scuba Mode` | Window title |
| `UIConfig.fps_history_size` | `30` | Frames averaged in the FPS counter |

## 🧩 Adding a gesture

1. In `core/gesture_registry.py`, create a class that inherits from `BaseGesture` and implements `detect(all_hands, width, height) -> bool`.
2. Register it in `main.py`:

```python
registry.register("my_gesture", MyGesture())
```

3. Read its state in the dictionary returned by `registry.detect_all(...)`.

## 🩺 Troubleshooting

* **`Could not open the camera.`** Another application may be using the camera, or the system privacy settings may be blocking access.
* **`Overlay video not found or empty`** Check that `assets/Scuba_Cat.mp4` exists and run the program from the project folder. On Linux and macOS the name is case-sensitive.
* **`Audio not found`** Check that `assets/audio.mp3` exists and run the program from the project folder.
* **`No frame received from the camera`** The camera stopped for a moment; the app retries and only exits after several consecutive failures.
* **`pip` cannot find `mediapipe==0.10.21`** Your Python version is too new. Create the virtual environment with Python 3.12.

## 🔗 Related project

Hand Sentinel applies hand-written geometric rules on top of the MediaPipe landmarks. For a learning-based approach on the same landmarks, see [**NeuralSign-LSM**](https://github.com/jp-software-dev/neural-sign-lsm), which trains a neural network to translate the Mexican Sign Language alphabet into text and speech.

## 👤 Author

Juan Pablo Mercado Arizmendi
