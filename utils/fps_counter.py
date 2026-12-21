# Importa el módulo time para usar relojes de alta precisión
import time

# Importa deque (cola de doble extremo) para manejar una lista móvil de marcas de tiempo
from collections import deque

class FPSCounter:
    def __init__(self, history_size: int = 30):
        # Crea una deque para guardar los tiempos de la cantidad de frames indicada (30 por defecto)
        # Al llegar al máximo, agregar un elemento nuevo descarta automáticamente el más antiguo
        self._timestamps: deque = deque(maxlen=history_size)

    def tick(self) -> float:
        # Obtiene una marca de tiempo muy precisa del momento en que se ejecuta esta línea
        now = time.perf_counter()
        
        # Agrega la marca de tiempo actual al final del historial
        self._timestamps.append(now)
        
        # Se necesitan al menos dos marcas de tiempo; los FPS requieren una diferencia de tiempo
        if len(self._timestamps) < 2:
            return 0.0
            
        # Calcula el tiempo total entre la marca más antigua (índice 0) y la más reciente (índice -1)
        elapsed = self._timestamps[-1] - self._timestamps[0]
        
        # FPS: intervalos entre frames (total de marcas menos 1) divididos por el tiempo transcurrido
        # El 'if elapsed > 0 else 0.0' evita dividir entre cero si la diferencia es extremadamente pequeña
        return (len(self._timestamps) - 1) / elapsed if elapsed > 0 else 0.0