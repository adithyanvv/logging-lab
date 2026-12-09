"""Three small FIFO queues; no standard-library queue is wrapped."""
from dataclasses import dataclass
from typing import Generic, Protocol, TypeVar

from common import EmptyQueueException, QueueFullException

T = TypeVar("T")


class Queue(Protocol, Generic[T]):
    def enqueue(self, item: T) -> None: ...
    def dequeue(self) -> T: ...
    def size(self) -> int: ...
    def is_empty(self) -> bool: ...
    def is_full(self) -> bool: ...


class CircularQueue(Generic[T]):
    def __init__(self, capacity):
        if capacity <= 0:
            raise ValueError("capacity must be positive")
        self._items, self._head, self._size = [None] * capacity, 0, 0

    def enqueue(self, item):
        if self.is_full():
            raise QueueFullException("circular queue is full")
        tail = (self._head + self._size) % len(self._items)
        self._items[tail] = item
        self._size += 1

    def dequeue(self):
        if self.is_empty():
            raise EmptyQueueException("cannot dequeue from an empty queue")
        item = self._items[self._head]
        self._items[self._head] = None
        self._head = (self._head + 1) % len(self._items)
        self._size -= 1
        return item

    def size(self): return self._size
    def is_empty(self): return self._size == 0
    def is_full(self): return self._size == len(self._items)


@dataclass
class _Node(Generic[T]):
    item: T
    next: object = None


class LinkedQueue(Generic[T]):
    def __init__(self): self._head = self._tail = None; self._size = 0
    def enqueue(self, item):
        node = _Node(item)
        if self._tail is None: self._head = self._tail = node
        else: self._tail.next = node; self._tail = node
        self._size += 1
    def dequeue(self):
        if self.is_empty(): raise EmptyQueueException("cannot dequeue from an empty queue")
        item = self._head.item
        self._head = self._head.next
        self._size -= 1
        if self._head is None: self._tail = None
        return item
    def size(self): return self._size
    def is_empty(self): return self._size == 0
    def is_full(self): return False


class PriorityQueue(Generic[T]):
    """FIFO among ties; cars with lower fuel consumption are served first."""
    def __init__(self): self._items = []
    def enqueue(self, item):
        index = len(self._items)
        while index and self._items[index - 1].consumption > item.consumption:
            index -= 1
        self._items.insert(index, item)
    def dequeue(self):
        if self.is_empty(): raise EmptyQueueException("cannot dequeue from an empty queue")
        return self._items.pop(0)
    def size(self): return len(self._items)
    def is_empty(self): return not self._items
    def is_full(self): return False
