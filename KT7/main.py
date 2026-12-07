from heapq import heappop, heappush
from itertools import count

bids = [
    {"id": 50, "name": "Ошибка оплаты", "priority": 9},
    {"id": 30, "name": "Сброс пароля", "priority": 4},
    {"id": 70, "name": "Интеграция API", "priority": 13},
    {"id": 20, "name": "Изменение профиля", "priority": 2},
    {"id": 40, "name": "Ошибка отчёта", "priority": 7},
    {"id": 60, "name": "Настройка уведомлений", "priority": 11},
    {"id": 80, "name": "Сбой сервера", "priority": 15},
    {"id": 10, "name": "Удаление аккаунта", "priority": 1},
    {"id": 25, "name": "Проблема входа", "priority": 3},
    {"id": 35, "name": "Экспорт данных", "priority": 5},
    {"id": 45, "name": "Возврат платежа", "priority": 8},
    {"id": 55, "name": "Подключение тарифа", "priority": 10},
    {"id": 65, "name": "Ошибка синхронизации", "priority": 12},
    {"id": 75, "name": "Недоступна база данных", "priority": 14},
    {"id": 90, "name": "Обновление реквизитов", "priority": 6},
]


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


def priority_queue(items):
    queue = PriorityQueue()

    for item in items:
        queue.enqueue(item, item["priority"])

    sorted_items = []
    while not queue.is_empty():
        sorted_items.append(queue.dequeue())

    return sorted_items


bids_by_priority = priority_queue(bids)

for bid in bids_by_priority:
    print(bid)
