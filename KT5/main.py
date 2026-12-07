from __future__ import annotations

from dataclasses import dataclass
from typing import Generic, TypeVar


T = TypeVar("T")


@dataclass
class TreeNode(Generic[T]):

    value: T
    left: TreeNode[T] | None = None
    right: TreeNode[T] | None = None


def build_max_heap(root: TreeNode[T] | None) -> TreeNode[T] | None:

    if root is None:
        return None

    def sift_down(node: TreeNode[T]) -> None:

        current = node
        while True:
            largest = current

            if (
                current.left is not None
                and current.left.value > largest.value
            ):
                largest = current.left

            if (
                current.right is not None
                and current.right.value > largest.value
            ):
                largest = current.right

            if largest is current:
                return

            current.value, largest.value = largest.value, current.value
            current = largest

    nodes: list[TreeNode[T]] = []
    stack = [root]

    while stack:
        node = stack.pop()
        nodes.append(node)

        if node.left is not None:
            stack.append(node.left)
        if node.right is not None:
            stack.append(node.right)

    for node in reversed(nodes):
        sift_down(node)

    return root

build_decreasing_heap = build_max_heap
