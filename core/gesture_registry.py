# Importa el módulo ABC (clase base abstracta) para crear la plantilla de todos los gestos
from abc import ABC, abstractmethod

# Importa math para calcular distancias entre coordenadas
import math

# Importa time para medir el periodo de gracia en segundos en lugar de frames
import time

# Importa los umbrales de los gestos para ajustarlos desde un solo lugar
from config.settings import GESTURE_CFG

class BaseGesture(ABC):
    # Obliga a que toda clase que herede de BaseGesture tenga un método 'detect'
    @abstractmethod
    def detect(self, all_hands: list, width: int, height: int) -> bool:
        ...

class ScubaCatGesture(BaseGesture):
    def __init__(self, cfg=GESTURE_CFG):
        # Guarda los umbrales que definen una pose válida
        self.cfg = cfg
        # IDs de los puntos que corresponden a las puntas de los 5 dedos
        self.tip_ids = [4, 8, 12, 16, 20]
        # Marca de tiempo del último frame con la pose completa (None = nunca)
        self._last_valid_time = None

    @staticmethod
    def _dist(landmark_list, a, b):
        # Devuelve la distancia euclidiana en píxeles entre dos puntos de la misma mano
        return math.hypot(landmark_list[a][1] - landmark_list[b][1],
                          landmark_list[a][2] - landmark_list[b][2])

    def scan_active_fingers(self, landmark_list):
        # Si la mano no tiene los 21 puntos, devuelve una lista que indica 5 dedos cerrados
        if len(landmark_list) != 21:
            return [0] * 5

        active = []

        # Pulgar: está abierto si la punta queda más lejos de la base del meñique (17) que su articulación interna (3).
        # Comparar distancias en vez de coordenadas X funciona con ambas manos, de palma o de dorso
        active.append(1 if self._dist(landmark_list, 4, 17) > self._dist(landmark_list, 3, 17) else 0)

        # Recorre los 4 dedos restantes
        for fid in range(1, 5):
            tip = self.tip_ids[fid]
            pip = tip - 2

            # Un dedo está abierto si la punta queda más lejos de la muñeca (0) que su articulación media (PIP).
            # A diferencia de comparar coordenadas Y, esto funciona con la mano inclinada u horizontal
            active.append(1 if self._dist(landmark_list, tip, 0) > self._dist(landmark_list, pip, 0) else 0)

        return active

    def detect(self, all_hands, width, height) -> bool:
        # Comprueba que haya exactamente dos manos en pantalla
        if len(all_hands) == 2:
            hand1 = all_hands[0]
            hand2 = all_hands[1]
            
            # Asegura que ambas manos estén completas (sin detecciones fantasma ni fallos)
            if len(hand1) == 21 and len(hand2) == 21:
                
                # Obtiene el punto central (base del dedo medio) de ambas manos
                cx1, cy1 = hand1[9][1], hand1[9][2]
                cx2, cy2 = hand2[9][1], hand2[9][2]
                
                # Calcula la distancia exacta entre los centros de ambas manos
                distance_between_hands = math.hypot(cx2 - cx1, cy2 - cy1)
                
                # Define la distancia mínima de separación (proporción del ancho de la pantalla)
                min_distance_required = width * self.cfg.min_hand_separation_ratio
                
                # Continúa solo si las manos están suficientemente separadas
                if distance_between_hands > min_distance_required:
                    
                    # Define el límite de la zona superior de la pantalla (la "zona del rostro")
                    face_zone_y_max = height * self.cfg.face_zone_ratio
                    
                    # Comprueba que al menos una mano esté levantada en la "zona del rostro"
                    if cy1 < face_zone_y_max or cy2 < face_zone_y_max:
                        
                        # Cuenta los dedos abiertos de ambas manos (sin importar cuál es izquierda o derecha)
                        fingers1 = sum(self.scan_active_fingers(hand1))
                        fingers2 = sum(self.scan_active_fingers(hand2))
                        
                        # Valida la pose: una mano debe estar cerrada y la otra abierta
                        closed, opened = self.cfg.max_fingers_closed, self.cfg.min_fingers_open
                        is_valid_pose = (fingers1 <= closed and fingers2 >= opened) or (fingers1 >= opened and fingers2 <= closed)

                        # Si la pose es válida, activa el combo y reinicia el temporizador de gracia
                        if is_valid_pose:
                            self._last_valid_time = time.perf_counter()
                            return True

        # Si el combo se rompe, se mantiene activo mientras dure el periodo de gracia
        if self._last_valid_time is not None:
            if time.perf_counter() - self._last_valid_time <= self.cfg.combo_grace_seconds:
                return True

        # Devuelve False si no se detecta el gesto y se agotó la tolerancia
        return False

class GestureRegistry:
    def __init__(self):
        # Diccionario vacío para guardar varios gestos distintos
        self._gestures = {}

    def register(self, name: str, gesture: BaseGesture):
        # Agrega un gesto nuevo al registro bajo un nombre específico
        self._gestures[name] = gesture

    def detect_all(self, all_hands, width, height) -> dict:
        # Recorre todos los gestos registrados, ejecuta su método detect()
        # y devuelve un diccionario con sus estados True/False
        return {
            name: gesture.detect(all_hands, width, height)
            for name, gesture in self._gestures.items()
        }