class Node:

    def __init__(self, key):
        self.key = key
        self.left = None
        self.right = None


class BinarySearchTree:

    def __init__(self):
        self.root = None

    def insert(self, key):
        if self.root is None:
            self.root = Node(key)
        else:
            self._insert_recursive(self.root, key)

    def _insert_recursive(self, current_node, key):
        if key < current_node.key:
            if current_node.left is None:
                current_node.left = Node(key)
            else:
                self._insert_recursive(current_node.left, key)
        else:
            if current_node.right is None:
                current_node.right = Node(key)
            else:
                self._insert_recursive(current_node.right, key)

    def get_inorder_list(self):
        result = []
        self._inorder_recursive(self.root, result)
        return result

    def _inorder_recursive(self, node, result):
        if node:
            self._inorder_recursive(node.left, result)
            result.append(node.key)
            self._inorder_recursive(node.right, result)

    def get_nth_element(self, i):
        inorder_nodes = self.get_inorder_list()

        if 0 <= i < len(inorder_nodes):
            return inorder_nodes[i]
        else:
            raise IndexError("индекс выходит за пределы размера дерева")



tree = BinarySearchTree()

nodes_to_insert = [17, 6, 5, 20, 19, 18, 11, 14, 12, 13, 2, 4, 10]

for node in nodes_to_insert:
    tree.insert(node)

print("элементы дерева в порядке in-order")
print(tree.get_inorder_list())

index = 5
try:
    element = tree.get_nth_element(index)
    print(f"\nэлемент под индексом {index}: {element}")
except IndexError as e:
    print(e)
