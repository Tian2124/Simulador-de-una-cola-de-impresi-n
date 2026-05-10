"""
Pruebas mínimas para validar:
- Funcionamiento de Queue
- Orden FIFO
- Procesamiento de trabajos
- Cálculo básico de métricas
"""
import sys
import os
import unittest

sys.path.insert(0, os.path.join(os.path.dirname(__file__), ".."))

from src.queue_ds import Queue
from src.models import PrintTask, Printer
from src.simulation import Simulation


# ──────────────────────────────────────────────
#  Tests: Queue
# ──────────────────────────────────────────────
class TestQueue(unittest.TestCase):

    def test_empty_on_creation(self):
        q = Queue()
        self.assertTrue(q.is_empty())
        self.assertEqual(q.size(), 0)

    def test_enqueue_increases_size(self):
        q = Queue()
        q.enqueue("a")
        q.enqueue("b")
        self.assertEqual(q.size(), 2)

    def test_fifo_order(self):
        """El primero en entrar debe ser el primero en salir."""
        q = Queue()
        for item in [10, 20, 30]:
            q.enqueue(item)
        self.assertEqual(q.dequeue(), 10)
        self.assertEqual(q.dequeue(), 20)
        self.assertEqual(q.dequeue(), 30)

    def test_dequeue_on_empty_raises(self):
        q = Queue()
        with self.assertRaises(IndexError):
            q.dequeue()

    def test_peek_does_not_remove(self):
        q = Queue()
        q.enqueue("x")
        self.assertEqual(q.peek(), "x")
        self.assertEqual(q.size(), 1)  # sigue en la cola

    def test_len_dunder(self):
        q = Queue()
        q.enqueue(1)
        q.enqueue(2)
        self.assertEqual(len(q), 2)

    def test_enqueue_dequeue_mixed(self):
        q = Queue()
        q.enqueue("a")
        q.enqueue("b")
        q.dequeue()
        q.enqueue("c")
        self.assertEqual(q.dequeue(), "b")
        self.assertEqual(q.dequeue(), "c")
        self.assertTrue(q.is_empty())


# ──────────────────────────────────────────────
#  Tests: PrintTask
# ──────────────────────────────────────────────
class TestPrintTask(unittest.TestCase):

    def test_valid_task(self):
        t = PrintTask(1, 10, 0)
        self.assertEqual(t.task_id, 1)
        self.assertEqual(t.pages, 10)
        self.assertEqual(t.arrival, 0)

    def test_zero_pages_raises(self):
        with self.assertRaises(ValueError):
            PrintTask(1, 0, 0)

    def test_negative_pages_raises(self):
        with self.assertRaises(ValueError):
            PrintTask(1, -5, 0)

    def test_negative_arrival_raises(self):
        with self.assertRaises(ValueError):
            PrintTask(1, 5, -1)

    def test_wait_time_before_start_is_none(self):
        t = PrintTask(1, 5, 0)
        self.assertIsNone(t.wait_time)

    def test_wait_time_after_start(self):
        t = PrintTask(1, 5, arrival=10)
        t.start_time = 25
        self.assertEqual(t.wait_time, 15)


# ──────────────────────────────────────────────
#  Tests: Printer
# ──────────────────────────────────────────────
class TestPrinter(unittest.TestCase):

    def test_idle_initially(self):
        p = Printer(10)
        self.assertFalse(p.is_busy())

    def test_busy_after_start(self):
        p = Printer(10)
        t = PrintTask(1, 5, 0)
        p.start_task(t, current_time=0)
        self.assertTrue(p.is_busy())

    def test_finishes_after_correct_ticks(self):
        # 10 ppm => 6 s/página; 1 página => 6 ticks
        p = Printer(10)
        t = PrintTask(1, 1, 0)
        p.start_task(t, 0)
        finished = None
        for _ in range(6):
            finished = p.tick(1)
        self.assertIsNotNone(finished)
        self.assertFalse(p.is_busy())

    def test_invalid_ppm_raises(self):
        with self.assertRaises(ValueError):
            Printer(0)


# ──────────────────────────────────────────────
#  Tests: Simulation & métricas
# ──────────────────────────────────────────────
class TestSimulation(unittest.TestCase):

    def _simple_tasks(self):
        return [
            PrintTask(1, 5, arrival=0),
            PrintTask(2, 3, arrival=10),
            PrintTask(3, 2, arrival=20),
        ]

    def test_all_tasks_processed(self):
        sim = Simulation(self._simple_tasks(), pages_per_minute=20)
        result = sim.run()
        self.assertEqual(result.total_processed, 3)

    def test_average_wait_nonnegative(self):
        sim = Simulation(self._simple_tasks(), pages_per_minute=20)
        result = sim.run()
        self.assertGreaterEqual(result.avg_wait_time, 0)

    def test_max_wait_task_is_a_print_task(self):
        sim = Simulation(self._simple_tasks(), pages_per_minute=20)
        result = sim.run()
        self.assertIsInstance(result.max_wait_task, PrintTask)

    def test_max_queue_size_at_least_one(self):
        sim = Simulation(self._simple_tasks(), pages_per_minute=20)
        result = sim.run()
        self.assertGreaterEqual(result.max_queue_size, 1)

    def test_empty_task_list(self):
        sim = Simulation([], pages_per_minute=10)
        result = sim.run()
        self.assertEqual(result.total_processed, 0)
        self.assertEqual(result.avg_wait_time, 0.0)
        self.assertIsNone(result.max_wait_task)

    def test_fifo_processing_order(self):
        """Las tareas deben procesarse en orden de llegada."""
        tasks = [
            PrintTask(1, 1, arrival=0),
            PrintTask(2, 1, arrival=5),
            PrintTask(3, 1, arrival=10),
        ]
        sim = Simulation(tasks, pages_per_minute=60)  # 1 s/página
        result = sim.run()
        ids = [t.task_id for t in result.all_tasks]
        self.assertEqual(ids, [1, 2, 3])

    def test_invalid_task_type_raises(self):
        with self.assertRaises(TypeError):
            Simulation(["no_es_un_task"])

    def test_single_task(self):
        sim = Simulation([PrintTask(1, 10, 0)], pages_per_minute=10)
        result = sim.run()
        self.assertEqual(result.total_processed, 1)
        self.assertEqual(result.max_wait_task.task_id, 1)


if __name__ == "__main__":
    unittest.main(verbosity=2)
