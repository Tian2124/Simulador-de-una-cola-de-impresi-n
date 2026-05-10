"""
Estructura de datos Queue implementada desde cero.
Utiliza una lista enlazada (nodos) para evitar el uso de deque o queue de Python.
"""


class Node:
    """Nodo individual de la lista enlazada."""
    def __init__(self, data):
        self.data = data
        self.next = None


class Queue:
    """
    Cola (FIFO) implementada con lista enlazada.
    - enqueue: agrega al final
    - dequeue: extrae del frente
    """

    def __init__(self):
        self._front = None   # primer elemento
        self._rear = None    # último elemento
        self._size = 0

    def enqueue(self, item):
        """Agrega un elemento al final de la cola."""
        new_node = Node(item)
        if self._rear is None:
            self._front = new_node
            self._rear = new_node
        else:
            self._rear.next = new_node
            self._rear = new_node
        self._size += 1

    def dequeue(self):
        """Extrae y retorna el elemento del frente. Lanza error si está vacía."""
        if self.is_empty():
            raise IndexError("dequeue() en una cola vacía")
        data = self._front.data
        self._front = self._front.next
        if self._front is None:
            self._rear = None
        self._size -= 1
        return data

    def peek(self):
        """Retorna el elemento del frente sin extraerlo."""
        if self.is_empty():
            raise IndexError("peek() en una cola vacía")
        return self._front.data

    def is_empty(self):
        return self._size == 0

    def size(self):
        return self._size

    def __len__(self):
        return self._size

    def __repr__(self):
        items = []
        current = self._front
        while current:
            items.append(repr(current.data))
            current = current.next
        return f"Queue([{', '.join(items)}])"
