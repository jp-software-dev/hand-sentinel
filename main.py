# Importa OpenCV para la captura de video y el procesamiento de imágenes
import cv2

# Importa Pygame para manejar la reproducción de audio
import pygame

# Importa el módulo logging para imprimir mensajes de estado y de error en la consola
import logging

# Importa sys para manejar salidas y cierres a nivel de sistema
import sys

# Importa threading para ejecutar la captura de la cámara en un hilo en segundo plano
import threading

# Importa time para pausar brevemente el hilo de captura cuando la cámara no entrega un frame
import time

# Importa queue para capturar el tiempo de espera agotado cuando no llega un frame a tiempo
import queue

# Importa los módulos propios para la detección de manos y el reconocimiento de gestos
from core.detector import HandSentinelDetector
from core.gesture_registry import GestureRegistry, ScubaCatGesture

# Importa el módulo de interfaz de usuario que maneja la pantalla y los elementos del HUD
from ui.display import HandSentinelUI

# Importa la configuración del detector y de la interfaz
from config.settings import DETECTOR_CFG, UI_CFG

# Importa un buffer de frames propio para manejar los cuadros de la cámara sin retrasos
from utils.frame_buffer import FrameBuffer

# Configura el sistema de logs para mostrar la hora, el nivel de severidad y el mensaje
logging.basicConfig(
    level=logging.INFO,
    format="%(asctime)s [%(levelname)s] %(name)s: %(message)s"
)

# Inicializa un logger específico para este script principal
logger = logging.getLogger(__name__)

# Cantidad de esperas consecutivas de 1 segundo sin frame antes de dar la cámara por perdida
MAX_FRAME_TIMEOUTS = 5

def capture_thread(cap, buffer, stop_event):
    # Se repite continuamente hasta que se active el evento de parada
    while not stop_event.is_set():
        # Intenta leer el frame más reciente de la cámara web
        success, frame = cap.read()
        
        # Si el frame se capturó bien, lo voltea en horizontal (efecto espejo) y lo guarda en el buffer
        if success:
            buffer.put(cv2.flip(frame, 1))
        else:
            # Espera un instante tras una lectura fallida para que el hilo no use el 100% de la CPU
            time.sleep(0.01)

    # Registra un mensaje cuando el bucle termina y el hilo finaliza
    logger.info("Capture thread finished.")

def main():
    # Inicializa el mezclador de audio de Pygame para poder reproducir sonidos
    pygame.mixer.init()
    
    # Accede a la cámara predeterminada del sistema (índice 0)
    cap = cv2.VideoCapture(0)

    # Comprueba que la cámara se haya abierto; si no, registra un error y sale del programa
    if not cap.isOpened():
        logger.error("Could not open the camera.")
        return 1

    # Crea un buffer seguro entre hilos con máximo 2 frames para evitar retrasos al procesar
    buffer = FrameBuffer(maxsize=2)
    
    # Crea un evento para avisar de forma segura al hilo en segundo plano cuándo debe detenerse
    stop_evt = threading.Event()
    
    # Prepara el hilo de la cámara, pasándole la cámara, el buffer y el evento de parada
    # 'daemon=True' hace que este hilo se cierre solo si el programa principal falla
    cap_thread = threading.Thread(
        target=capture_thread, args=(cap, buffer, stop_evt), daemon=True
    )
    
    # Inicia el hilo de captura de la cámara
    cap_thread.start()

    # Inicializa la detección de manos con los valores de confianza del archivo de configuración
    detector = HandSentinelDetector(
        max_hands=DETECTOR_CFG.max_hands,
        detection_con=DETECTOR_CFG.detection_confidence,
        track_con=DETECTOR_CFG.tracking_confidence
    )

    # Crea un registro para administrar y guardar todos los gestos activos
    registry = GestureRegistry()
    
    # Registra el gesto 'scuba_cat' para que el registro lo monitoree
    registry.register("scuba_cat", ScubaCatGesture())

    # Inicializa la interfaz de usuario y carga los archivos de video y audio
    ui = HandSentinelUI(
        video_path=UI_CFG.video_path,
        audio_path=UI_CFG.audio_path
    )

    # Muestra un mensaje de inicio para avisar que el sistema está listo
    logger.info("Hand Sentinel started. Press 'q' to quit.")

    # Cuenta cuántas veces seguidas la cámara no entregó un frame a tiempo
    frame_timeouts = 0

    try:
        # Inicia el bucle principal para procesar los frames
        while True:
            try:
                # Intenta obtener el frame más reciente del buffer en segundo plano
                frame = buffer.get()
                frame_timeouts = 0
            except queue.Empty:
                # Una pausa corta de la cámara no debe cerrar la app; solo se rinde tras varias esperas
                frame_timeouts += 1
                logger.warning("No frame received from the camera (%d/%d).", frame_timeouts, MAX_FRAME_TIMEOUTS)
                if frame_timeouts >= MAX_FRAME_TIMEOUTS:
                    logger.error("Camera stopped delivering frames. Shutting down.")
                    break
                continue

            # Obtiene el alto y el ancho del frame actual
            height, width = frame.shape[:2]

            # Procesa el frame para detectar manos; devuelve el frame dibujado y la lista de puntos
            frame, all_hands = detector.process_frame(frame)

            # Evalúa la posición actual de las manos con todos los gestos registrados
            gestures = registry.detect_all(all_hands, width, height)
            
            # Obtiene el estado del gesto 'scuba_cat' (True si está activo, False si no)
            combo_active = gestures.get("scuba_cat", False)

            # Dibuja el HUD y los efectos visuales sobre el frame según el estado del combo
            frame = ui.draw_hud(frame, combo_active=combo_active)
            
            # Muestra el frame procesado en la ventana de la aplicación
            ui.show_window(frame, UI_CFG.window_name)

            # Espera 1 milisegundo y revisa si se presionó la tecla 'q' para salir del bucle
            if cv2.waitKey(1) & 0xFF == ord('q'):
                break

            # Se detiene si el usuario cierra la ventana con la 'X'; si no, imshow la volvería a abrir
            if cv2.getWindowProperty(UI_CFG.window_name, cv2.WND_PROP_VISIBLE) < 1:
                break

    # Maneja el caso en que el usuario detiene el script a la fuerza (p. ej. con Ctrl+C)
    except KeyboardInterrupt:
        logger.info("Interrupted by the user.")

    # Garantiza que el hardware y las ventanas se liberen correctamente al detener el script
    finally:
        # Activa el evento de parada para que el hilo en segundo plano se detenga
        stop_evt.set()
        
        # Espera hasta 2 segundos a que el hilo de captura termine de forma segura
        cap_thread.join(timeout=2.0)
        
        # Libera la cámara web
        cap.release()
        
        # Apaga el mezclador de audio de Pygame
        pygame.mixer.quit()
        
        # Cierra todas las ventanas abiertas de OpenCV
        cv2.destroyAllWindows()
        
        # Registra un último mensaje de confirmación
        logger.info("Hand Sentinel closed successfully.")

    # Devuelve 0 para indicar que el programa terminó sin errores fatales
    return 0

# Comprueba si el script se ejecuta directamente (no importado como módulo)
if __name__ == "__main__":
    # Ejecuta la función principal y sale con su código de retorno
    sys.exit(main())