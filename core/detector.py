# Importa OpenCV para la manipulación de imágenes
import cv2

# Importa la biblioteca MediaPipe de Google para el rastreo de manos con IA
import mediapipe as mp

class HandSentinelDetector:
    def __init__(self, mode=False, max_hands=2, detection_con=0.5, track_con=0.5):
        # Carga el módulo de la solución MediaPipe Hands
        self.mp_hands = mp.solutions.hands
        
        # Carga las utilidades de dibujo para mostrar los puntos de la mano en pantalla
        self.mp_draw = mp.solutions.drawing_utils
        
        # Inicializa el modelo de rastreo de manos con los parámetros recibidos
        self.hands = self.mp_hands.Hands(
            static_image_mode=mode,             # False trata la entrada como un flujo de video (más rápido)
            max_num_hands=max_hands,            # Limita el rastreo a un máximo de 2 manos
            model_complexity=0,                 # 0 es el modelo más rápido; 1 es más preciso pero más lento
            min_detection_confidence=float(detection_con),
            min_tracking_confidence=float(track_con)
        )
        
        # Variable interna para guardar los últimos resultados de detección sin procesar
        self._results = None

    def process_frame(self, img, draw=True):
        # Obtiene el alto y el ancho del frame actual de la cámara
        height, width = img.shape[:2]

        # Convierte la imagen de BGR (formato de OpenCV) a RGB (el que requiere MediaPipe)
        img_rgb = cv2.cvtColor(img, cv2.COLOR_BGR2RGB)
        
        # Bloquea la escritura de la imagen para mejorar el rendimiento antes de pasarla a la IA
        img_rgb.flags.writeable = False
        
        # Procesa la imagen con el modelo de IA para encontrar manos
        self._results = self.hands.process(img_rgb)
        
        # Vuelve a habilitar la escritura de la imagen
        img_rgb.flags.writeable = True

        # Lista vacía donde se guardan las coordenadas procesadas de todas las manos detectadas
        all_hands = []

        # Si no se encontraron manos, devuelve la imagen sin cambios y la lista vacía
        if not self._results.multi_hand_landmarks:
            return img, all_hands

        # Recorre cada mano detectada por la IA
        for hand_lms in self._results.multi_hand_landmarks:
            # Si draw es True, dibuja las líneas del esqueleto y los puntos rojos sobre la imagen original
            if draw:
                self.mp_draw.draw_landmarks(img, hand_lms, self.mp_hands.HAND_CONNECTIONS)

            # Crea una lista estructurada con los puntos de esta mano
            # Convierte las coordenadas normalizadas (0.0 a 1.0) en píxeles multiplicando por el ancho y el alto
            hand_data = [
                [pid, int(lm.x * width), int(lm.y * height)]
                for pid, lm in enumerate(hand_lms.landmark)
            ]
            
            # Agrega la mano ya procesada a la lista principal
            all_hands.append(hand_data)

        # Devuelve la imagen modificada (con dibujos) y la lista ordenada de coordenadas
        return img, all_hands