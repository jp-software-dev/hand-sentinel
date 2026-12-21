# Importa el módulo queue para crear una estructura segura entre hilos que guarde frames
import queue

class FrameBuffer:
    def __init__(self, maxsize=2):
        # Inicializa una Queue segura entre hilos que contendrá los frames
        # Por defecto limita el tamaño a 2 frames para procesar solo los datos más recientes
        self.queue = queue.Queue(maxsize=maxsize)

    def put(self, frame):
        # Comprueba si la cola ya alcanzó su capacidad máxima
        if self.queue.full():
            try:
                # Si está llena, quita sin esperar el frame más antiguo para hacer espacio
                self.queue.get_nowait()
            except queue.Empty:
                # Si la cola se vació justo antes de quitar un elemento, ignora el error y continúa
                pass
                
        # Inserta en la cola el frame recién capturado
        self.queue.put(frame)

    def get(self):
        # Extrae y devuelve el frame más antiguo disponible en el buffer
        # Si la cola está vacía, espera hasta 1.0 segundo a que llegue un frame antes de fallar
        return self.queue.get(timeout=1.0)