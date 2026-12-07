class MinHeap:
    def __init__(self):
        self.heap = []

    def insert(self, val):
        # добавление элемента в кучу
        self.heap.append(val) # добавляем в самый конец
        self._sift_up(len(self.heap) - 1) # поднимаем элемент на его место

    def extract_min(self):
        # извлечение минимального элемента
        if not self.heap:
            return None
        if len(self.heap) == 1:
            return self.heap.pop()

        root = self.heap[0]
        self.heap[0] = self.heap.pop() # заменяем корень последним элементом
        self._sift_down(0) # опускаем элемент на его место
        return root

    def _sift_up(self, index):
        # поднятие элемента вверх (просеивание вверх)
        parent = (index - 1) // 2
        # Пока мы не в корне и текущий элемент меньше своего родителя
        if index > 0 and self.heap[index] < self.heap[parent]:
            # Меняем их местами
            self.heap[index], self.heap[parent] = self.heap[parent], self.heap[index]
            # Рекурсивно проверяем родителя
            self._sift_up(parent)

    def _sift_down(self, index):
        # опускание элемента вниз (просеивание вниз)
        smallest = index
        left = 2 * index + 1
        right = 2 * index + 2

        # ищем кто меньше, текущий узел, левый потомоу или правый потомок
        if left < len(self.heap) and self.heap[left] < self.heap[smallest]:
            smallest = left
        if right < len(self.heap) and self.heap[right] < self.heap[smallest]:
            smallest = right

        # если один из потомков оказался меньше, меняем местами
        if smallest != index:
            self.heap[index], self.heap[smallest] = self.heap[smallest], self.heap[index]
            self._sift_down(smallest)


my_custom_heap = MinHeap()
my_custom_heap.insert(20)
my_custom_heap.insert(5)
my_custom_heap.insert(15)
my_custom_heap.insert(2)

print("внутренний массив ручной кучи:", my_custom_heap.heap)
print("извлекаем минимум:", my_custom_heap.extract_min())
print("массив после извлечения:", my_custom_heap.heap)
