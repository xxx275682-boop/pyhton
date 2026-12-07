class Node:
    def __init__(self, value):
        self.value = value
        self.left = None
        self.right = None

#массив чисел [1, 2, 3, 4, 5, 6, 7, 8, 9, 10], исполнитель [5]
root = Node(5)
root.left = Node(2)
root.right = Node(8)
root.left.left = Node(0)
root.left.right = Node(4)
root.right.left = Node(6)
root.right.right = Node(9)
root.left.left.right= Node(1)
root.left.right.left = Node(3)
root.right.left.right = Node(7)
root.right.right.right = Node(10)




# print("структура бинарного дерева поиска:")
# print("        ", root.value)
# print("       /   \\")
# print("     ", root.left.value, "   ", root.right.value)
# print("     / \\   / \\")
# print("   ", root.left.left.value, " ", root.left.right.value, root.right.left.value, " ", root.right.right.value)
# print("    |   | |   |")
# print("   ", root.left.left.right.value, " ", root.left.right.left.value, root.right.left.right.value, " ", root.right.right.right.value)