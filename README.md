# Hand Sentinel: motor de visión por computadora ✋🤖

<p align="left">
  <img src="https://img.shields.io/badge/Python-3776AB?style=for-the-badge&logo=python&logoColor=white" />
  <img src="https://img.shields.io/badge/OpenCV-5C3EE8?style=for-the-badge&logo=opencv&logoColor=white" />
  <img src="https://img.shields.io/badge/MediaPipe-00C0A8?style=for-the-badge&logo=google&logoColor=white" />
  <img src="https://img.shields.io/badge/Pygame-Audio-FF6F00?style=for-the-badge" />
</p>

**Hand Sentinel** es un motor de visión por computadora en tiempo real escrito en Python. Usa la red neuronal **MediaPipe Hands** de Google para seguir 21 puntos de cada mano (hasta 2 manos, 42 puntos) con una cámara web común. Un clasificador geométrico de gestos lee esos puntos y, cuando reconoce la pose «Scuba», muestra un video con pantalla verde superpuesto y con audio, sin tocar el teclado ni el ratón.

## ✨ Funciones principales

* **Seguimiento de dos manos:** 21 puntos por mano, ambas a la vez, con la red neuronal preentrenada de MediaPipe.
* **Detección de dedos sin importar la rotación:** un dedo cuenta como abierto cuando su punta está más lejos de la muñeca que su articulación media, así que funciona con manos inclinadas u horizontales, de palma o de dorso, y con cualquiera de las dos.
* **Multimedia activada por gestos:** la pose reconocida inicia un video con *chroma key* (a sus FPS originales) y un sonido en bucle; ambos se detienen al terminar la pose.
* **Activación estable:** un breve periodo de gracia evita que el efecto parpadee si el seguimiento se pierde un instante.
* **Baja latencia:** la cámara se lee en un hilo en segundo plano hacia un búfer de 2 cuadros, así que siempre se procesa el más reciente.
* **Gestos ampliables:** los gestos nuevos heredan de `BaseGesture` y se agregan a `GestureRegistry`.
* **Configuración centralizada:** umbrales, rutas y tamaños de la interfaz están en `config/settings.py`.

## ⚙️ Cómo funciona

```text
Cámara ──► hilo de captura ──► FrameBuffer (2 cuadros)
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

1. **Captura:** un hilo en segundo plano lee la cámara, voltea la imagen en espejo y la guarda en un pequeño búfer seguro entre hilos.
2. **Detección:** MediaPipe devuelve los puntos de cada mano detectada, convertidos a coordenadas en píxeles.
3. **Clasificación:** cada gesto registrado evalúa los puntos y devuelve `True`/`False`.
4. **Dibujo:** la interfaz pinta el HUD y, mientras el combo está activo, superpone el video y reproduce el audio.

## 🗂️ Estructura del proyecto

```text
hand-sentinel/
├── assets/
│   ├── Scuba_Cat.mp4        # Video con pantalla verde
│   └── audio.mp3            # Sonido mientras el combo está activo
├── config/
│   └── settings.py          # DetectorConfig, GestureConfig y UIConfig
├── core/
│   ├── detector.py          # Envoltura del seguimiento de manos de MediaPipe
│   └── gesture_registry.py  # BaseGesture, ScubaCatGesture y GestureRegistry
├── ui/
│   └── display.py           # Video con chroma key, audio y HUD
├── utils/
│   ├── fps_counter.py       # Contador de FPS con media móvil
│   └── frame_buffer.py      # Búfer seguro entre hilos con los últimos cuadros
├── main.py                  # Punto de entrada y bucle principal
└── requirements.txt
```

## 🛠 Tecnologías

* **Lenguaje:** Python 3.9 – 3.12 (MediaPipe 0.10.21 no admite versiones más nuevas)
* **Visión por computadora:** OpenCV
* **Seguimiento de manos (red neuronal):** MediaPipe Hands
* **Clasificación de gestos:** reglas geométricas sobre los puntos de la mano
* **Audio:** mezclador de Pygame
* **Cálculo y arreglos:** NumPy

## 🚀 Instalación y configuración inicial

1. Clona el repositorio:

```bash
git clone https://github.com/jp-software-dev/hand-sentinel.git
```

2. Entra a la carpeta del proyecto:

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

En Linux o macOS usa `python3.12 -m venv venv` y `source venv/bin/activate`. Puedes cambiar `3.12` por otra versión compatible que tengas instalada.

4. Instala las dependencias:

```bash
pip install -r requirements.txt
```

5. Ejecuta el motor desde la carpeta del proyecto:

```bash
python main.py
```

## 🎮 Uso: el gesto «Scuba»

Con la cámara encendida, Hand Sentinel dibuja los puntos de tus manos en tiempo real. El combo se detecta cuando se cumple **todo** lo siguiente:

* **Ambas manos** se ven completas en la imagen.
* Las manos están **separadas** al menos un 15 % del ancho de la imagen.
* Al menos **una mano está en la parte superior** (55 % de arriba, a la altura de la cara).
* **Una mano está cerrada** (0 a 1 dedos abiertos) y **la otra abierta** (4 a 5 dedos abiertos).

Una forma natural de hacerlo: cierra el puño frente a la boca (el «regulador») y levanta la otra mano abierta, como un buzo. El detector no sigue tu cara, así que solo importan las condiciones anteriores.

Mientras el combo está activo, el video de Scuba Cat aparece arriba a la derecha, el audio se repite y el HUD muestra `COMBO DETECTED`. El efecto dura 0.7 s después de deshacer la pose para evitar parpadeos.

Los textos en pantalla y los mensajes de consola están en inglés.

### Controles

* Presiona **`q`** o cierra la ventana para salir.

## 🔧 Configuración

Todos los valores ajustables están en [`config/settings.py`](config/settings.py):

| Parámetro | Por defecto | Descripción |
| --- | --- | --- |
| `DetectorConfig.max_hands` | `2` | Número máximo de manos que se siguen |
| `DetectorConfig.detection_confidence` | `0.5` | Confianza mínima para detectar una mano |
| `DetectorConfig.tracking_confidence` | `0.5` | Confianza mínima para seguir una mano |
| `GestureConfig.combo_grace_seconds` | `0.7` | Segundos que el combo sigue activo al romper la pose |
| `GestureConfig.min_hand_separation_ratio` | `0.15` | Distancia mínima entre manos (proporción del ancho) |
| `GestureConfig.face_zone_ratio` | `0.55` | Parte superior de la imagen considerada zona de la cara |
| `GestureConfig.max_fingers_closed` | `1` | Máximo de dedos abiertos en la mano «cerrada» |
| `GestureConfig.min_fingers_open` | `4` | Mínimo de dedos abiertos en la mano «abierta» |
| `UIConfig.video_path` / `audio_path` | `assets/...` | Archivos multimedia del efecto |
| `UIConfig.cat_overlay_size` | `(180, 180)` | Recuadro donde se ajusta el video (conserva la proporción) |
| `UIConfig.window_name` | `Hand Sentinel - Scuba Mode` | Título de la ventana |
| `UIConfig.fps_history_size` | `30` | Cuadros promediados en el contador de FPS |

## 🧩 Agregar un gesto

1. Crea en `core/gesture_registry.py` una clase que herede de `BaseGesture` e implemente `detect(all_hands, width, height) -> bool`.
2. Regístrala en `main.py`:

```python
registry.register("my_gesture", MyGesture())
```

3. Lee su estado en el diccionario que devuelve `registry.detect_all(...)`.

## 🩺 Solución de problemas

* **`Could not open the camera.`** Puede que otra aplicación esté usando la cámara o que la privacidad del sistema bloquee el acceso.
* **`Overlay video not found or empty`** Comprueba que exista `assets/Scuba_Cat.mp4` y ejecuta el programa desde la carpeta del proyecto. En Linux y macOS el nombre distingue mayúsculas.
* **`Audio not found`** Comprueba que exista `assets/audio.mp3` y ejecuta el programa desde la carpeta del proyecto.
* **`No frame received from the camera`** La cámara se detuvo un momento; la app reintenta y solo se cierra tras varios fallos seguidos.
* **`pip` no encuentra `mediapipe==0.10.21`** Tu versión de Python es demasiado nueva. Crea el entorno virtual con Python 3.12.

## 🔗 Proyecto relacionado

Hand Sentinel aplica reglas geométricas escritas a mano sobre los puntos de MediaPipe. Para un enfoque con aprendizaje sobre los mismos puntos, consulta [**NeuralSign-LSM**](https://github.com/jp-software-dev/neural-sign-lsm), que entrena una red neuronal para traducir el alfabeto de la Lengua de Señas Mexicana a texto y voz.

## 👤 Autor

Juan Pablo Mercado Arizmendi
