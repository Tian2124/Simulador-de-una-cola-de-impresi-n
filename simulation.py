"""
Clases para modelar trabajos de impresión y la impresora.
"""


class PrintTask:
    """
    Representa un trabajo de impresión individual.

    Atributos:
        task_id   : identificador único
        pages     : cantidad de páginas
        arrival   : segundo de simulación en que llegó
    """

    def __init__(self, task_id: int, pages: int, arrival: int):
        if pages <= 0:
            raise ValueError(f"El trabajo {task_id} debe tener al menos 1 página (recibido: {pages})")
        if arrival < 0:
            raise ValueError(f"El tiempo de llegada no puede ser negativo (recibido: {arrival})")

        self.task_id = task_id
        self.pages = pages
        self.arrival = arrival          # segundo de llegada
        self.start_time = None          # segundo en que empieza a imprimirse
        self.finish_time = None         # segundo en que termina

    @property
    def wait_time(self):
        """Tiempo que esperó en cola antes de ser atendido (segundos)."""
        if self.start_time is None:
            return None
        return self.start_time - self.arrival

    @property
    def print_duration(self):
        """Duración real de impresión (segundos)."""
        if self.finish_time is None or self.start_time is None:
            return None
        return self.finish_time - self.start_time

    def __repr__(self):
        return (f"PrintTask(id={self.task_id}, pages={self.pages}, "
                f"arrival={self.arrival}s)")


class Printer:
    """
    Simula una impresora que procesa trabajos de uno en uno.

    Parámetros:
        pages_per_minute : velocidad de impresión (páginas por minuto)
    """

    def __init__(self, pages_per_minute: int = 10):
        if pages_per_minute <= 0:
            raise ValueError("La velocidad de la impresora debe ser mayor que 0")
        self.pages_per_minute = pages_per_minute
        self._seconds_per_page = 60.0 / pages_per_minute
        self._current_task: PrintTask = None
        self._time_remaining: float = 0        # segundos restantes para tarea actual

    def is_busy(self):
        return self._current_task is not None

    def start_task(self, task: PrintTask, current_time: int):
        """Comienza a imprimir el trabajo dado."""
        if self.is_busy():
            raise RuntimeError("La impresora ya está ocupada")
        self._current_task = task
        task.start_time = current_time
        self._time_remaining = task.pages * self._seconds_per_page

    def tick(self, seconds: int = 1):
        """
        Avanza el reloj de simulación en 'seconds' segundos.
        Retorna el trabajo terminado si se completó en este tick, o None.
        """
        if not self.is_busy():
            return None

        self._time_remaining -= seconds
        if self._time_remaining <= 0:
            finished = self._current_task
            self._current_task = None
            self._time_remaining = 0
            return finished
        return None

    def finish_task(self, current_time: int):
        """Marca la tarea actual como terminada (usado cuando tick detecta fin)."""
        if self._current_task:
            self._current_task.finish_time = current_time

    @property
    def current_task(self):
        return self._current_task

    def __repr__(self):
        status = f"imprimiendo tarea {self._current_task.task_id}" if self.is_busy() else "libre"
        return f"Printer({self.pages_per_minute} ppm, {status})"
