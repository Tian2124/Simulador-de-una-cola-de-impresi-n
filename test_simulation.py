"""
Motor de simulación de la cola de impresión.
Orquesta la llegada de trabajos, la cola y el procesamiento.
"""
from src.queue_ds import Queue
from src.models import PrintTask, Printer


class SimulationResult:
    """Contiene todas las métricas calculadas al finalizar."""

    def __init__(self):
        self.total_processed: int = 0
        self.avg_wait_time: float = 0.0
        self.max_wait_task: PrintTask = None
        self.max_queue_size: int = 0
        self.all_tasks: list = []
        self.log: list = []          # eventos segundo a segundo (para UI)

    def __repr__(self):
        return (
            f"=== Resultados de Simulación ===\n"
            f"Trabajos procesados    : {self.total_processed}\n"
            f"Tiempo promedio espera : {self.avg_wait_time:.2f} s\n"
            f"Mayor espera           : Tarea {self.max_wait_task.task_id if self.max_wait_task else 'N/A'} "
            f"({self.max_wait_task.wait_time if self.max_wait_task else 0} s)\n"
            f"Tamaño máximo de cola  : {self.max_queue_size}\n"
        )


class Simulation:
    """
    Ejecuta la simulación completa segundo a segundo.

    Parámetros:
        tasks            : lista de PrintTask con llegadas definidas
        pages_per_minute : velocidad de la impresora
        duration         : duración máxima de simulación en segundos
    """

    def __init__(self, tasks: list, pages_per_minute: int = 10, duration: int = None):
        if not isinstance(tasks, list):
            raise TypeError("tasks debe ser una lista de PrintTask")

        # validar tipos
        for t in tasks:
            if not isinstance(t, PrintTask):
                raise TypeError(f"Elemento inválido en tasks: {t}")

        self.tasks = sorted(tasks, key=lambda t: t.arrival)
        self.printer = Printer(pages_per_minute)
        self.duration = duration or self._auto_duration()

    def _auto_duration(self):
        """Calcula duración suficiente para procesar todos los trabajos."""
        if not self.tasks:
            return 0
        total_pages = sum(t.pages for t in self.tasks)
        last_arrival = max(t.arrival for t in self.tasks)
        seconds_to_print = (total_pages / self.printer.pages_per_minute) * 60
        return int(last_arrival + seconds_to_print + 60)

    def run(self, progress_callback=None) -> SimulationResult:
        """
        Ejecuta la simulación.
        progress_callback(second, log_entry): llamado cada segundo si se provee.
        """
        result = SimulationResult()

        if not self.tasks:
            result.log.append((0, "Sin trabajos para procesar."))
            return result

        queue = Queue()
        pending = list(self.tasks)          # trabajos aún no llegados
        completed: list[PrintTask] = []
        task_index = 0

        for second in range(self.duration + 1):

            # 1) Llegan nuevos trabajos
            while task_index < len(pending) and pending[task_index].arrival <= second:
                job = pending[task_index]
                queue.enqueue(job)
                log_entry = (second, f"⬆ Tarea {job.task_id} llegó ({job.pages} pág.)")
                result.log.append(log_entry)
                if progress_callback:
                    progress_callback(second, log_entry[1])
                task_index += 1

            # 2) Actualizar tamaño máximo de cola
            if queue.size() > result.max_queue_size:
                result.max_queue_size = queue.size()

            # 3) Tick de la impresora
            if self.printer.is_busy():
                finished = self.printer.tick(1)
                if finished:
                    finished.finish_time = second
                    completed.append(finished)
                    log_entry = (second, f"✔ Tarea {finished.task_id} terminó (espera: {finished.wait_time}s)")
                    result.log.append(log_entry)
                    if progress_callback:
                        progress_callback(second, log_entry[1])

            # 4) Si la impresora está libre y hay trabajos, tomar el siguiente
            if not self.printer.is_busy() and not queue.is_empty():
                next_job = queue.dequeue()
                self.printer.start_task(next_job, second)
                log_entry = (second, f"🖨 Imprimiendo tarea {next_job.task_id} ({next_job.pages} pág.)")
                result.log.append(log_entry)
                if progress_callback:
                    progress_callback(second, log_entry[1])

            # Terminar si ya no hay nada pendiente
            if task_index >= len(pending) and queue.is_empty() and not self.printer.is_busy():
                break

        # Calcular métricas
        result.total_processed = len(completed)
        result.all_tasks = completed

        if completed:
            wait_times = [t.wait_time for t in completed if t.wait_time is not None]
            result.avg_wait_time = sum(wait_times) / len(wait_times) if wait_times else 0
            result.max_wait_task = max(completed, key=lambda t: t.wait_time or 0)

        return result
