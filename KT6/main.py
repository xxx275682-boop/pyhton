from heapq import heappop, heappush
from itertools import count


class PriorityQueue:

    def __init__(self):
        self._items = []
        self._order = count()

    def enqueue(self, item, priority):
        heappush(self._items, (-priority, next(self._order), item))

    def dequeue(self):
        if self.is_empty():
            raise IndexError("невозможно извлечь элемент из пустой очереди")

        return heappop(self._items)[2]

    def peek(self):
        if self.is_empty():
            raise IndexError("невозможно получить элемент из пустой очереди")

        return self._items[0][2]

    def is_empty(self):
        return not self._items

    def __len__(self):
        return len(self._items)


def priority_queue():
    return PriorityQueue()


queue = priority_queue()

queue.enqueue("обычная задача", 1)
queue.enqueue("срочная задачв", 10)
print(queue.dequeue())