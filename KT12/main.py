"""Реестр оборудования: метод цепочек и три вида открытой адресации.

Запуск main.py печатает отчёт по всем этапам задания.
Используются только списки, собственные классы, dataclass и Enum.
"""
from dataclasses import dataclass
from enum import Enum


def validate_id(key):
    if type(key) is not int or key <= 0:
        raise ValueError("Инвентарный номер должен быть положительным целым числом")


def validate_capacity(capacity):
    if type(capacity) is not int or capacity < 2:
        raise ValueError("Размер таблицы должен быть целым числом не меньше 2")


@dataclass(eq=False)
class Equipment:
    id: int
    name: str
    room: str
    status: str

    def __post_init__(self):
        validate_id(self.id)

    def __eq__(self, other):
        if not isinstance(other, Equipment):
            return NotImplemented
        return self.id == other.id


def division_hash(key, capacity):
    return key % capacity


def mixed_hash(key, capacity):
    return ((7 * key + 3) % 101) % capacity


@dataclass
class Distribution:
    addresses: list
    occupied: int
    empty: int
    collisions: int
    max_bucket: int
    load: float


def analyze_distribution(keys, capacity, hash_function):
    validate_capacity(capacity)
    counts = [0] * capacity
    addresses = []
    collisions = 0
    for key in keys:
        validate_id(key)
        address = hash_function(key, capacity)
        addresses.append((key, address))
        if counts[address] > 0:
            collisions += 1
        counts[address] += 1
    occupied = sum(count > 0 for count in counts)
    return Distribution(addresses, occupied, capacity - occupied,
                        collisions, max(counts), len(addresses) / capacity)


def is_prime(number):
    if type(number) is not int or number < 2:
        return False
    divisor = 2
    while divisor * divisor <= number:
        if number % divisor == 0:
            return False
        divisor += 1
    return True


def next_prime(number):
    number = max(2, number)
    while not is_prime(number):
        number += 1
    return number


@dataclass
class InsertResult:
    success: bool
    probes: int = 0
    collisions: int = 0
    index: int | None = None
    message: str = ""

    def __bool__(self):
        return self.success


class ChainNode:
    def __init__(self, equipment):
        self.data = equipment
        self.next = None


class ChainedHashTable:
    def __init__(self, capacity=13):
        validate_capacity(capacity)
        self.capacity = capacity
        self.size = 0
        self.buckets = [None] * capacity

    def insert(self, equipment):
        validate_id(equipment.id)
        index = division_hash(equipment.id, self.capacity)
        node = self.buckets[index]
        tail = None
        comparisons = 0
        while node is not None:
            comparisons += 1
            if node.data.id == equipment.id:
                return InsertResult(False, comparisons, 1, index, "Повторный id")
            tail = node
            node = node.next
        if tail is None:
            self.buckets[index] = ChainNode(equipment)
        else:
            tail.next = ChainNode(equipment)
        self.size += 1
        # Для цепочек probes означает число сравнений ключей;
        # коллизия вставки — непустой домашний бакет.
        return InsertResult(True, comparisons, int(tail is not None), index)

    def search(self, equipment_id):
        validate_id(equipment_id)
        node = self.buckets[division_hash(equipment_id, self.capacity)]
        comparisons = 0
        while node is not None:
            comparisons += 1
            if node.data.id == equipment_id:
                return node.data, comparisons
            node = node.next
        return None, comparisons

    def update(self, equipment_id, room=None, status=None):
        record, _ = self.search(equipment_id)
        if record is None:
            return False
        if room is not None:
            record.room = room
        if status is not None:
            record.status = status
        return True

    def delete(self, equipment_id):
        validate_id(equipment_id)
        index = division_hash(equipment_id, self.capacity)
        node = self.buckets[index]
        previous = None
        while node is not None:
            if node.data.id == equipment_id:
                if previous is None:
                    self.buckets[index] = node.next
                else:
                    previous.next = node.next
                self.size -= 1
                return True
            previous, node = node, node.next
        return False

    def contains(self, equipment_id):
        return self.search(equipment_id)[0] is not None

    def load_factor(self):
        return self.size / self.capacity

    def bucket_keys(self, index):
        keys = []
        node = self.buckets[index]
        while node is not None:
            keys.append(node.data.id)
            node = node.next
        return keys

    def display(self):
        for index in range(self.capacity):
            keys = self.bucket_keys(index)
            print(f"{index:2}: " + (" → ".join(map(str, keys)) or "—"))

    def rehash(self, new_capacity):
        validate_capacity(new_capacity)
        replacement = ChainedHashTable(new_capacity)
        for head in self.buckets:
            node = head
            while node is not None:
                replacement.insert(node.data)
                node = node.next
        self.capacity = replacement.capacity
        self.buckets = replacement.buckets
        self.size = replacement.size


EMPTY = object()
DELETED = object()


class Strategy(Enum):
    LINEAR = "Линейное пробирование"
    QUADRATIC = "Квадратичное пробирование"
    DOUBLE = "Двойное хеширование"


class OpenAddressHashTable:
    def __init__(self, capacity=13, strategy=Strategy.LINEAR, auto_resize=False):
        validate_capacity(capacity)
        if not is_prime(capacity):
            raise ValueError("Для открытой адресации требуется простой размер")
        if not isinstance(strategy, Strategy):
            raise ValueError("Неизвестная стратегия пробирования")
        self.capacity = capacity
        self.size = 0
        self.deleted_count = 0
        self.data = [EMPTY] * capacity
        self.strategy = strategy
        self.auto_resize = auto_resize

    def _indices(self, key):
        home = division_hash(key, self.capacity)
        step = 1 + key % (self.capacity - 1)
        for i in range(self.capacity):
            if self.strategy == Strategy.LINEAR:
                yield (home + i) % self.capacity
            elif self.strategy == Strategy.QUADRATIC:
                yield (home + i * i) % self.capacity
            else:
                yield (home + i * step) % self.capacity

    def _locate_insert(self, key):
        first_deleted = None
        probes = collisions = 0
        for index in self._indices(key):
            probes += 1
            cell = self.data[index]
            if cell is EMPTY:
                target = index if first_deleted is None else first_deleted
                return InsertResult(True, probes, collisions, target)
            if cell is DELETED:
                if first_deleted is None:
                    first_deleted = index
            else:
                collisions += 1
                if cell.id == key:
                    return InsertResult(False, probes, collisions, index, "Повторный id")
        if first_deleted is not None:
            return InsertResult(True, probes, collisions, first_deleted)
        return InsertResult(False, probes, collisions, None,
                            "Нет доступной ячейки в последовательности пробирования")

    def insert(self, equipment):
        validate_id(equipment.id)
        result = self._locate_insert(equipment.id)
        if result.message == "Повторный id":
            return result
        if self.auto_resize and (self.size + 1) / self.capacity > 0.70:
            self.rehash(next_prime(2 * self.capacity))
            result = self._locate_insert(equipment.id)
        # Квадратичная последовательность может исчерпаться и при наличии EMPTY.
        if self.auto_resize and not result.success:
            self.rehash(next_prime(2 * self.capacity))
            result = self._locate_insert(equipment.id)
        if result.success:
            if self.data[result.index] is DELETED:
                self.deleted_count -= 1
            self.data[result.index] = equipment
            self.size += 1
        # Счётчики описывают размещение в итоговой таблице, без рехеширования.
        return result

    def search(self, equipment_id):
        validate_id(equipment_id)
        visited = []
        for index in self._indices(equipment_id):
            visited.append(index)
            cell = self.data[index]
            if cell is EMPTY:
                break
            if cell is not DELETED and cell.id == equipment_id:
                return cell, visited, len(visited)
        return None, visited, len(visited)

    def update(self, equipment_id, room=None, status=None):
        record, _, _ = self.search(equipment_id)
        if record is None:
            return False
        if room is not None:
            record.room = room
        if status is not None:
            record.status = status
        return True

    def delete(self, equipment_id):
        record, visited, _ = self.search(equipment_id)
        if record is None:
            return False
        self.data[visited[-1]] = DELETED
        self.size -= 1
        self.deleted_count += 1
        return True

    def contains(self, equipment_id):
        return self.search(equipment_id)[0] is not None

    def load_factor(self):
        return self.size / self.capacity

    def used_factor(self):
        return (self.size + self.deleted_count) / self.capacity

    def rehash(self, new_capacity):
        replacement = OpenAddressHashTable(new_capacity, self.strategy)
        for cell in self.data:
            if cell is not EMPTY and cell is not DELETED:
                result = replacement.insert(cell)
                if not result:
                    # Исходная таблица сохраняется, если новый размер не подходит.
                    raise ValueError("Не удалось разместить записи при рехешировании")
        self.capacity = replacement.capacity
        self.data = replacement.data
        self.size = replacement.size
        self.deleted_count = 0

    def display(self):
        for index, cell in enumerate(self.data):
            value = "—" if cell is EMPTY else "DELETED" if cell is DELETED else str(cell.id)
            print(f"{index:2}: {value}")


def initial_equipment():
    return [Equipment(26, "Проектор", "A-201", "Свободно"),
            Equipment(39, "3D-принтер", "A-305", "Обслуживание"),
            Equipment(52, "Осциллограф", "B-214", "Свободно"),
            Equipment(14, "Ноутбук", "A-108", "Выдано"),
            Equipment(27, "Маршрутизатор", "B-214", "Свободно"),
            Equipment(40, "Набор микроконтроллеров", "A-305", "Выдано"),
            Equipment(16, "Веб-камера", "A-108", "Свободно"),
            Equipment(29, "Графический планшет", "A-201", "Обслуживание"),
            Equipment(42, "Лазерный принтер", "A-108", "Свободно")]


def print_search(table, key):
    record, visited, probes = table.search(key)
    path = " → ".join(str(i) + ("(DELETED)" if table.data[i] is DELETED else "")
                      for i in visited)
    print(f"Поиск {key}: {path}; проверок: {probes}; найден: {record is not None}")


def demonstrate():
    print("Этапы 1–2. Модель записи и распределение")
    for invalid in (0, -1):
        try:
            Equipment(invalid, "Некорректная запись", "", "")
        except ValueError as error:
            print(f"id={invalid}: отклонён ({error})")
    keys = [item.id for item in initial_equipment()]
    for function in (division_hash, mixed_hash):
        result = analyze_distribution(keys, 13, function)
        print(f"\n{function.__name__}: {result.addresses}")
        print(f"Занято: {result.occupied}; пусто: {result.empty}; "
              f"коллизий: {result.collisions}; максимум: {result.max_bucket}; α={result.load:.3f}")

    print("\nЭтап 3. Закрытая адресация — метод цепочек")
    chained = ChainedHashTable()
    for item in initial_equipment():
        chained.insert(item)
    chained.display()
    print(f"α={chained.load_factor():.3f}")
    for key in (42, 91):
        record, comparisons = chained.search(key)
        path = chained.bucket_keys(key % chained.capacity)[:comparisons]
        print(f"Поиск {key}: {path}; сравнений: {comparisons}; найден: {record is not None}")
    print("Повторная вставка 27:", chained.insert(Equipment(27, "Повтор", "", "")).message)
    chained.update(27, room="B-310", status="Выдано")
    print("Обновлённая запись:", chained.search(27)[0])
    chained.insert(Equipment(195, "Документ-камера", "B-210", "Свободно"))
    chained.delete(39)
    print("После удаления 39: 52 найден —", chained.contains(52),
          "; 195 найден —", chained.contains(195))
    chained.insert(Equipment(351, "VR-шлем", "B-212", "Свободно"))
    chained.display()

    for strategy in Strategy:
        print(f"\nЭтапы 4–5. Открытая адресация — {strategy.value}")
        table = OpenAddressHashTable(strategy=strategy)
        total_probes = total_collisions = 0
        for item in initial_equipment():
            result = table.insert(item)
            total_probes += result.probes
            total_collisions += result.collisions
            print(f"id={item.id}: индекс={result.index}, пробирований={result.probes}, "
                  f"занятых ячеек={result.collisions}")
        table.display()
        print(f"Всего: занятых ячеек={total_collisions}, пробирований={total_probes}")
        print("Этап 7. Сравнение поиска")
        for key in (42, 91):
            print_search(table, key)
        print("Этап 8. Удаление и повторное использование ячейки")
        table.insert(Equipment(195, "Документ-камера", "B-210", "Свободно"))
        table.delete(39)
        print_search(table, 195)
        deleted_index = next(i for i, cell in enumerate(table.data) if cell is DELETED)
        # Намеренно испорченная ячейка только на время учебного эксперимента.
        try:
            table.data[deleted_index] = EMPTY
            print("При ошибочной замене DELETED на EMPTY:")
            print_search(table, 195)
        finally:
            table.data[deleted_index] = DELETED
        result = table.insert(Equipment(351, "VR-шлем", "B-212", "Свободно"))
        print(f"351 использует удалённую ячейку {result.index}")
        table.display()
        print(f"size={table.size}, α={table.load_factor():.3f}, used={table.used_factor():.3f}")
        print("Этап 9. Автоматическое расширение")
        table.auto_resize = True
        table.insert(Equipment(54, "Набор датчиков", "A-305", "Свободно"))
        table.display()
        print(f"capacity={table.capacity}, size={table.size}, "
              f"deleted_count={table.deleted_count}, α={table.load_factor():.3f}")
    print("\nЛинейное пробирование образует непрерывные группы занятых ячеек. "
          "Ключи, попавшие в такую группу, проходят до её конца и увеличивают её: "
          "это первичная кластеризация.")
    print("DELETED сохраняет путь пробирования. EMPTY завершает поиск, поэтому "
          "замена удалённой ячейки на EMPTY скрывает записи дальше по пути.")


@dataclass
class Metrics:
    collisions: int
    insertion_average: float
    insertion_maximum: int
    success_average: float
    failure_average: float
    longest_chain: int
    empty: int
    rejected: int
    size: int


def experiment_keys(count):
    """Воспроизводимый генератор; уникальность проверяется обычным списком."""
    keys = []
    state = 2026
    while len(keys) < count:
        state = (1103515245 * state + 12345) % (2 ** 31)
        key = 1 + state % 1000000
        if key not in keys:
            keys.append(key)
    return keys


def measure(table, keys, missing_keys):
    collisions = total = maximum = rejected = 0
    accepted = []
    for key in keys:
        result = table.insert(Equipment(key, "Оборудование", "A-101", "Свободно"))
        collisions += result.collisions
        total += result.probes
        maximum = max(maximum, result.probes)
        if result:
            accepted.append(key)
        else:
            rejected += 1
    successful = sum(table.search(key)[-1] for key in accepted)
    unsuccessful = sum(table.search(key)[-1] for key in missing_keys)
    if isinstance(table, ChainedHashTable):
        lengths = [len(table.bucket_keys(i)) for i in range(table.capacity)]
        longest = max(lengths)
        empty = lengths.count(0)
    else:
        longest = 0  # У открытой адресации внешних цепочек нет.
        empty = sum(cell is EMPTY for cell in table.data)
    return Metrics(collisions, total / len(keys), maximum,
                   successful / len(accepted) if accepted else 0,
                   unsuccessful / len(missing_keys), longest, empty, rejected, table.size)


def run_experiment():
    print("\nЭтап 10. Эксперимент, m=101, авторасширение отключено")
    print("Число ключей: round(α·101). Общие префиксы генератора с seed=2026.")
    print("Неуспешный поиск: 101 ключ 2000001..2000101 (вне диапазона генератора).")
    print("В ячейках: коллизии / средняя вставка / максимум вставки / "
          "средний успешный поиск / средний неуспешный поиск / макс. цепочка / пусто / отказов.")
    print("Для цепочек вставка и поиск измеряются сравнениями ключей; "
          "для открытой адресации — проверками ячеек. Коллизии цепочек — вставки "
          "в непустой бакет, коллизии открытой адресации — встречи активных ячеек.")
    print("Длина цепочки для открытой адресации обозначена «—».")
    print("Заполнение | Цепочки | Линейное | Квадратичное | Двойное")
    for load in (0.25, 0.50, 0.70, 0.85):
        keys = experiment_keys(round(load * 101))
        tables = [ChainedHashTable(101)]
        tables.extend(OpenAddressHashTable(101, strategy) for strategy in Strategy)
        cells = []
        for table in tables:
            metric = measure(table, keys, list(range(2000001, 2000102)))
            longest = str(metric.longest_chain) if isinstance(table, ChainedHashTable) else "—"
            cells.append(f"{metric.collisions} / {metric.insertion_average:.2f} / "
                         f"{metric.insertion_maximum} / {metric.success_average:.2f} / "
                         f"{metric.failure_average:.2f} / {longest} / {metric.empty} / {metric.rejected} "
                         f"(n={metric.size}, α={table.load_factor():.3f})")
        print(f"{load:.2f} | " + " | ".join(cells))
    print("При квадратичном пробировании возможен отказ до заполнения массива: "
          "последовательность посещает не все ячейки. Отказы и фактическое "
          "заполнение указаны явно; средняя вставка включает неудачные попытки.")


if __name__ == "__main__":
    demonstrate()
    run_experiment()
