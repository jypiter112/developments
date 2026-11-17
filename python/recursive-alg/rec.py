
class Node:
    def __init__(self, value):
        self.value = value
        self.left: Node
        self.right: Node

    def isRoot(self) -> bool:
        if self.value == None:
            return False
        return self.value == 0

class Tree:
    def __init__(self, node: Node):
        self.root = node

    def getRoot(self) -> Node:
        return self.root

def build(value: int, depth: int) -> Node:
    node = Node(value)
    if depth > 0:
        node.left = build(value + 1, depth - 1)
        node.right = build(value + 2, depth -1)
    return node

    

if __name__ == "__main__":
    try:
        tree = Tree(build(0, 5))
        for i in range(6):
            if next == None:
                break
            next = tree.getRoot()
            print(tree.getRoot().value)
    except KeyboardInterrupt:
        pass
