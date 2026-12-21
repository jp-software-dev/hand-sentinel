# Importa el decorador dataclass para crear fácilmente clases que solo guardan datos
from dataclasses import dataclass

# El decorador @dataclass(frozen=True) hace la clase de solo lectura (constantes)
@dataclass(frozen=True)
class DetectorConfig:
    # Número máximo de manos que debe buscar la cámara
    max_hands: int = 2
    # Confianza mínima (de 0.0 a 1.0) necesaria para registrar la detección de una mano
    detection_confidence: float = 0.5
    # Confianza mínima necesaria para seguir rastreando una mano entre frames
    tracking_confidence: float = 0.5

@dataclass(frozen=True)
class GestureConfig:
    # Segundos que el combo sigue activo tras romperse el gesto (periodo de gracia, sin depender de los FPS)
    combo_grace_seconds: float = 0.7
    # Distancia mínima requerida entre las dos manos (15% del ancho de la pantalla)
    min_hand_separation_ratio: float = 0.15
    # Parte superior de la pantalla considerada "zona del rostro" (55% superior)
    face_zone_ratio: float = 0.55
    # Máximo de dedos abiertos permitidos en la mano "cerrada"
    max_fingers_closed: int = 1
    # Mínimo de dedos abiertos requeridos en la mano "abierta"
    min_fingers_open: int = 4

@dataclass(frozen=True)
class UIConfig:
    # Rutas de los archivos multimedia necesarios
    video_path: str = "assets/Scuba_Cat.mp4"
    audio_path: str = "assets/audio.mp3"
    # Tamaño objetivo para escalar el video del gato superpuesto
    cat_overlay_size: tuple = (180, 180)
    # Texto que se muestra en la barra de título de la ventana
    window_name: str = "Hand Sentinel - Scuba Mode"
    # Cantidad de frames que se consideran para calcular el promedio de FPS
    fps_history_size: int = 30

# Crea instancias globales e inmutables de la configuración para importarlas en toda la app
DETECTOR_CFG = DetectorConfig()
GESTURE_CFG  = GestureConfig()
UI_CFG       = UIConfig()