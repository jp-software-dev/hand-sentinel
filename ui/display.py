# Importa OpenCV para la manipulación de imágenes y el procesamiento de video
import cv2

# Importa NumPy para manejar matrices y arreglos de color de forma eficiente
import numpy as np

# Importa Pygame para administrar y reproducir archivos de audio
import pygame

# Importa logging para mostrar advertencias o errores en la consola
import logging

# Importa time para reproducir el video a su propia velocidad, sin depender de los FPS de la cámara
import time

# Importa el contador FPSCounter para medir y mostrar el rendimiento de la aplicación
from utils.fps_counter import FPSCounter

# Importa la configuración de la interfaz: tamaños, rutas y título de ventana en un solo lugar
from config.settings import UI_CFG

# Inicializa el logger de este módulo
logger = logging.getLogger(__name__)

class CatVideoProcessor:
    def __init__(self, path: str, target_size: tuple = (180, 180)):
        # Lista vacía para guardar en memoria todos los frames procesados del video
        self.frames = []

        # Velocidad nativa del video (se lee en _preprocess; 30 FPS si el archivo no la indica)
        self.fps = 30.0

        # Preprocesa el video al inicializar para evitar retrasos después
        self._preprocess(path, target_size)

        # Momento en que empezó la reproducción; el frame actual se calcula con el tiempo transcurrido
        self._start_time = time.perf_counter()

    def _preprocess(self, path: str, size: tuple):
        # Abre el archivo de video desde la ruta indicada
        cap = cv2.VideoCapture(path)

        # Guarda los FPS propios del video para que la velocidad no dependa de la cámara
        native_fps = cap.get(cv2.CAP_PROP_FPS)
        if native_fps and native_fps > 0:
            self.fps = native_fps
        
        # Define los límites inferior y superior del verde de la pantalla en formato HSV
        lower_green = np.array([35, 40, 40])
        upper_green = np.array([85, 255, 255])

        # Tamaño final (ancho, alto) de cada frame, calculado con el primero para mantener la proporción
        fit_size = None

        # Recorre todos los frames del video hasta que termine
        while True:
            ret, frame = cap.read()
            if not ret:
                # Sale del bucle si no quedan frames por leer
                break

            # Escala el video para que quepa en el recuadro sin deformarse (un video vertical sigue vertical)
            if fit_size is None:
                src_h, src_w = frame.shape[:2]
                scale = min(size[0] / src_w, size[1] / src_h)
                fit_size = (max(1, int(src_w * scale)), max(1, int(src_h * scale)))
            frame = cv2.resize(frame, fit_size, interpolation=cv2.INTER_AREA)
            
            # Convierte el frame de BGR a HSV para filtrar colores más fácilmente
            hsv = cv2.cvtColor(frame, cv2.COLOR_BGR2HSV)
            
            # Crea una máscara que aísla el fondo verde (blanco donde hay verde, negro en el resto)
            mask = cv2.inRange(hsv, lower_green, upper_green)
            
            # Invierte la máscara para que el sujeto (el gato) sea blanco y el fondo negro
            mask_inv = cv2.bitwise_not(mask)
            
            # Extrae el primer plano (el sujeto) aplicando la máscara invertida al frame original
            fg = cv2.bitwise_and(frame, frame, mask=mask_inv)
            
            # Guarda en memoria el primer plano procesado y la máscara verde original
            self.frames.append((fg, mask))

        # Libera el archivo de video una vez procesados todos los frames
        cap.release()

        # Sin frames el overlay nunca aparece, así que se avisa del problema en la consola
        if not self.frames:
            logger.warning("Overlay video not found or empty: %s", path)

    def restart(self):
        # Rebobina la reproducción para que el video empiece desde el primer frame
        self._start_time = time.perf_counter()

    def next_frame(self) -> tuple:
        # Si el video no se cargó o no tiene frames, no devuelve nada
        if not self.frames:
            return None, None

        # Elige el frame según el tiempo transcurrido. El módulo (%) regresa a 0 al llegar al final
        elapsed = time.perf_counter() - self._start_time
        index = int(elapsed * self.fps) % len(self.frames)

        # Devuelve los datos del frame solicitado
        return self.frames[index]

class HandSentinelUI:
    def __init__(self, video_path: str = UI_CFG.video_path, audio_path: str = UI_CFG.audio_path):
        # Inicializa el contador de FPS para monitorear el rendimiento
        self.fps_counter = FPSCounter(UI_CFG.fps_history_size)

        # Inicializa el procesador de video para precargar el archivo con pantalla verde
        self.cat_processor = CatVideoProcessor(video_path, UI_CFG.cat_overlay_size)
        
        # Indicador de si el efecto de sonido se está reproduciendo
        self._is_audio_playing = False

        # Recuerda el estado del combo del frame anterior para saber cuándo se activa
        self._was_active = False
        
        # Carga el archivo de audio en memoria
        self._audio = self._load_audio(audio_path)

    def _load_audio(self, path: str):
        # Intenta cargar el archivo de audio con Pygame
        try:
            return pygame.mixer.Sound(path)
        except pygame.error:
            # Si el archivo falta o está dañado, registra una advertencia y devuelve None
            logger.warning("Audio not found: %s", path)
            return None

    def _handle_audio(self, combo_active: bool):
        # Si el combo está activo, el audio aún no suena y el archivo se cargó bien
        if combo_active and not self._is_audio_playing and self._audio:
            # Reproduce el audio en bucle infinito (loops=-1)
            self._audio.play(loops=-1)
            self._is_audio_playing = True
            
        # Si el combo termina pero el audio sigue sonando
        elif not combo_active and self._is_audio_playing and self._audio:
            # Detiene la reproducción del audio
            self._audio.stop()
            self._is_audio_playing = False

    def _overlay_cat(self, frame: np.ndarray) -> np.ndarray:
        # Obtiene el siguiente frame (primer plano y máscara) del video precargado
        fg, mask = self.cat_processor.next_frame()
        
        # Si no hay datos de video, devuelve el frame de la cámara sin cambios
        if fg is None:
            return frame
            
        # Obtiene el alto y el ancho del video superpuesto
        h, w = fg.shape[:2]

        # Mide la etiqueta de estado para que el recuadro verde tenga exactamente su ancho
        label = 'SCUBA MODE: ACTIVE'
        (text_w, _), _ = cv2.getTextSize(label, cv2.FONT_HERSHEY_SIMPLEX, 0.5, 2)

        # El recuadro mide lo que el elemento más ancho (video o etiqueta), anclado arriba a la derecha
        box_w = max(w, text_w)
        box_x2 = frame.shape[1] - 20
        box_x1 = box_x2 - box_w

        # Coordenadas Y (de arriba a abajo) donde se coloca el video
        y1, y2 = 20, 20 + h

        # Centra el video horizontalmente dentro del recuadro
        x1 = box_x1 + (box_w - w) // 2
        x2 = x1 + w

        # Omite el overlay si el frame es demasiado pequeño (el recorte daría una ROI que no coincide)
        if box_x1 < 0 or y2 > frame.shape[0]:
            return frame

        # Selecciona la región de interés (ROI) del frame de la cámara donde irá el video
        roi = frame[y1:y2, x1:x2]

        # Oscurece en la ROI el área donde se colocará el sujeto (el gato)
        bg = cv2.bitwise_and(roi, roi, mask=mask)

        # Combina ese fondo con el primer plano del sujeto y lo devuelve al frame de la cámara
        frame[y1:y2, x1:x2] = cv2.add(bg, fg)

        # Dibuja un borde verde alrededor del recuadro (mismo ancho que la etiqueta de abajo)
        cv2.rectangle(frame, (box_x1, y1-5), (box_x2, y2+5), (0,255,0), 2)

        # Agrega la etiqueta justo debajo del recuadro, centrada para que sus bordes coincidan
        text_x = box_x1 + (box_w - text_w) // 2
        cv2.putText(frame, label, (text_x, y2+25),
                    cv2.FONT_HERSHEY_SIMPLEX, 0.5, (0,255,0), 2)

        return frame

    def draw_hud(self, frame: np.ndarray, combo_active: bool = False) -> np.ndarray:
        # Comprueba si hay que iniciar o detener el audio según el estado del combo
        self._handle_audio(combo_active)
        
        # Reinicia el video desde el principio cada vez que se activa el combo
        if combo_active and not self._was_active:
            self.cat_processor.restart()
        self._was_active = combo_active

        # Si se detecta el gesto correcto, superpone el video en la pantalla
        if combo_active:
            frame = self._overlay_cat(frame)
            
        # Actualiza el contador y obtiene los cuadros por segundo actuales
        fps = self.fps_counter.tick()
        
        # Color del texto: verde si el combo está activo, rojo si está en espera
        color = (0,255,0) if combo_active else (0,0,255)
        
        # Texto de estado según si el usuario está haciendo el gesto
        status = 'COMBO DETECTED' if combo_active else 'WAITING FOR GESTURE...'
        
        # Dibuja los FPS actuales arriba a la izquierda en color cian
        cv2.putText(frame, f'FPS: {fps:.0f}', (10,30),
                    cv2.FONT_HERSHEY_SIMPLEX, 0.7, (255,255,0), 2)
                    
        # Dibuja el estado de detección justo debajo del contador de FPS
        cv2.putText(frame, status, (10,70),
                    cv2.FONT_HERSHEY_SIMPLEX, 0.7, color, 2)
                    
        return frame

    def show_window(self, frame: np.ndarray, name: str = UI_CFG.window_name):
        # Muestra el frame final en una ventana de escritorio con el título indicado
        cv2.imshow(name, frame)