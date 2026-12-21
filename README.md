# Hand Sentinel: Motor de Visión por Computadora ✋🤖

<p align="left">
  <img src="https://img.shields.io/badge/Python-3776AB?style=for-the-badge&logo=python&logoColor=white" />
  <img src="https://img.shields.io/badge/OpenCV-5C3EE8?style=for-the-badge&logo=opencv&logoColor=white" />
  <img src="https://img.shields.io/badge/MediaPipe-00C0A8?style=for-the-badge&logo=google&logoColor=white" />
  <img src="https://img.shields.io/badge/Pygame-Audio-FF6F00?style=for-the-badge" />
</p>

**Hand Sentinel** es un motor de visión por computadora en tiempo real escrito en Python. Usa la red neuronal **MediaPipe Hands** de Google para rastrear 21 puntos de referencia (*landmarks*) en cada mano (hasta 2 manos, 42 puntos) desde una cámara web común. Un clasificador geométrico de gestos lee esos puntos y, cuando reconoce la pose "Scuba", muestra un video superpuesto con pantalla verde y audio, sin tocar el teclado ni el ratón.

## ✨ Características principales

* **Rastreo de ambas manos:** 21 puntos por mano, las dos manos a la vez, con la red neuronal preentrenada de MediaPipe.
* **Detección de dedos invariante a la rotación:** un dedo cuenta como abierto cuando su punta está más lejos de la muñeca que su articulación media, así que la detección funciona con las manos inclinadas u horizontales, de palma o de dorso, y con cualquiera de las dos.
* **Multimedia activada por gestos:** la pose reconocida inicia un video con *chroma key* (a sus FPS originales) y un sonido en bucle; ambos se detienen cuando termina la pose.
* **Activación estable:** un breve periodo de gracia, medido en tiempo, evita que el efecto parpadee si el rastreo se pierde un momento.
* **Baja latencia:** la cámara se lee en un hilo en segundo plano hacia un buffer de 2 frames, por lo que siempre se procesa el más reciente.
* **Gestos extensibles:** los gestos nuevos heredan de `BaseGesture` y se agregan al `GestureRegistry`.
* **Configuración centralizada:** los umbrales, rutas y tamaños de la interfaz están en `config/settings.py`.

## ⚙️ Cómo funciona

```text
Cámara web ──► hilo de captura ──► FrameBuffer (2 frames)
                                        │
                                        ▼
             HandSentinelDetector (MediaPipe Hands, 21 puntos/mano)
                                        │
                                        ▼
             GestureRegistry ──► ScubaCatGesture (reglas geométricas)
                                        │ ¿combo activo?
                                        ▼
             HandSentinelUI ──► video superpuesto + audio + HUD (FPS, estado)
```

1. **Captura:** un hilo secundario lee la cámara, refleja la imagen y la guarda en un pequeño buffer seguro entre hilos.
2. **Detección:** MediaPipe devuelve los puntos de cada mano detectada, convertidos a coordenadas en píxeles.
3. **Clasificación:** cada gesto registrado evalúa los puntos y devuelve `True`/`False`.
4. **Renderizado:** la interfaz dibuja el HUD y, mientras el combo está activo, superpone el video y reproduce el audio.

## 🗂️ Estructura del proyecto

```text
hand-sentinel/
├── assets/
│   ├── Scuba_Cat.mp4        # Video con pantalla verde
│   └── audio.mp3            # Sonido que suena mientras el combo está activo
├── config/
│   └── settings.py          # DetectorConfig, GestureConfig y UIConfig
├── core/
│   ├── detector.py          # Envoltura del rastreo de manos de MediaPipe
│   └── gesture_registry.py  # BaseGesture, ScubaCatGesture y GestureRegistry
├── ui/
│   └── display.py           # Video con chroma key, audio y HUD
├── utils/
│   ├── fps_counter.py       # Contador de FPS con promedio móvil
│   └── frame_buffer.py      # Buffer seguro entre hilos que conserva solo los últimos frames
├── main.py                  # Punto de entrada y bucle principal
└── requirements.txt
```

## 🛠 Tecnologías utilizadas

* **Lenguaje:** Python 3.9 – 3.12 (MediaPipe 0.10.14 no es compatible con versiones más nuevas)
* **Visión por computadora:** OpenCV
* **Rastreo de manos (red neuronal):** MediaPipe Hands
* **Clasificación de gestos:** reglas geométricas sobre los puntos de la mano
* **Audio:** mezclador de Pygame
* **Matemáticas / arreglos:** NumPy

## 🚀 Instalación y configuración

1. Clona el repositorio:

```bash
git clone https://github.com/jp-software-dev/hand-sentinel.git
```

2. Entra en la carpeta del proyecto:

```bash
cd hand-sentinel
```

3. (Recomendado) Crea y activa un entorno virtual. En Windows:

```bash
py -3.12 -m venv venv
```

```bash
venv\Scripts\activate
```

En Linux/macOS usa `python3.12 -m venv venv` y `source venv/bin/activate`. Puedes cambiar `3.12` por otra versión compatible que tengas instalada.

4. Instala las dependencias:

```bash
pip install -r requirements.txt
```

5. Ejecuta el motor desde la carpeta del proyecto:

```bash
python main.py
```

## 🎮 Uso: el gesto "Scuba"

Con la cámara activa, Hand Sentinel dibuja en tiempo real los puntos de tus manos. El combo se detecta cuando se cumple **todo** esto:

* **Las dos manos** se ven completas en la imagen.
* Las manos están **separadas** al menos un 15% del ancho de la imagen.
* Al menos **una mano está en la parte superior de la imagen** (55% superior, a la altura del rostro).
* **Una mano está cerrada** (0–1 dedos abiertos) y **la otra abierta** (4–5 dedos abiertos).

Una forma natural de hacerlo: cierra el puño frente a la boca (el "regulador") y levanta la otra mano abierta, como un buzo. El detector no rastrea tu rostro, así que solo importan las condiciones anteriores.

Mientras el combo está activo, el video de Scuba Cat aparece en la esquina superior derecha, el audio se repite en bucle y el HUD muestra `COMBO DETECTED`. El efecto se mantiene 0.7 s después de romper la pose para evitar parpadeos.

Los textos en pantalla y los mensajes de consola están en inglés.

### Controles

* Presiona **`q`** o cierra la ventana para salir.

## 🔧 Configuración

Todos los valores ajustables están en [`config/settings.py`](config/settings.py):

| Parámetro | Valor por defecto | Descripción |
| --- | --- | --- |
| `DetectorConfig.max_hands` | `2` | Máximo de manos rastreadas |
| `DetectorConfig.detection_confidence` | `0.5` | Confianza mínima para detectar una mano |
| `DetectorConfig.tracking_confidence` | `0.5` | Confianza mínima para seguir rastreando una mano |
| `GestureConfig.combo_grace_seconds` | `0.7` | Segundos que el combo sigue activo tras romper la pose |
| `GestureConfig.min_hand_separation_ratio` | `0.15` | Distancia mínima entre las manos (proporción del ancho) |
| `GestureConfig.face_zone_ratio` | `0.55` | Parte superior de la imagen considerada zona del rostro |
| `GestureConfig.max_fingers_closed` | `1` | Máximo de dedos abiertos en la mano "cerrada" |
| `GestureConfig.min_fingers_open` | `4` | Mínimo de dedos abiertos en la mano "abierta" |
| `UIConfig.video_path` / `audio_path` | `assets/...` | Archivos multimedia del efecto |
| `UIConfig.cat_overlay_size` | `(180, 180)` | Recuadro al que se ajusta el video (se mantiene la proporción) |
| `UIConfig.window_name` | `Hand Sentinel - Scuba Mode` | Título de la ventana |
| `UIConfig.fps_history_size` | `30` | Frames que se promedian para el contador de FPS |

## 🧩 Cómo agregar un gesto

1. Crea una clase en `core/gesture_registry.py` que herede de `BaseGesture` e implemente `detect(all_hands, width, height) -> bool`.
2. Regístrala en `main.py`:

```python
registry.register("my_gesture", MyGesture())
```

3. Lee su estado en el diccionario que devuelve `registry.detect_all(...)`.

## 🩺 Solución de problemas

* **`Could not open the camera.`** Puede que otra aplicación esté usando la cámara o que el sistema operativo bloquee el acceso en su configuración de privacidad.
* **`Overlay video not found or empty`** Comprueba que exista `assets/Scuba_Cat.mp4` y ejecuta el programa desde la carpeta del proyecto. El nombre distingue mayúsculas en Linux/macOS.
* **`Audio not found`** Comprueba que exista `assets/audio.mp3` y ejecuta el programa desde la carpeta del proyecto.
* **`No frame received from the camera`** La cámara se detuvo un momento; la app reintenta y solo se cierra tras varios fallos seguidos.
* **`pip` no encuentra `mediapipe==0.10.14`** Tu versión de Python es demasiado nueva. Crea el entorno virtual con Python 3.12.

## 🔗 Proyecto relacionado

Hand Sentinel usa los puntos de MediaPipe con reglas geométricas escritas a mano. Si buscas un enfoque con aprendizaje sobre los mismos puntos, consulta [**NeuralSign-LSM**](https://github.com/jp-software-dev/neural-sign-lsm), que entrena una red neuronal para traducir el alfabeto de la Lengua de Señas Mexicana a texto y voz.

## 👤 Autor

Juan Pablo Mercado Arizmendi
