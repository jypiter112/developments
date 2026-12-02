class Node:
    def __init__(self, value=0):
        self.left = None
        self.right = None
        self.value = value

"""
Solmun lapset ovat pienempiä kuin vahnempansa
"""
class MaxHeap:
    def __init__(self, rootval=1):
        self.root = Node(rootval)
        self.left = None
        self.right = None
    
    def peek(self) -> Node:
        return self.root
    
    def _find_bottom(self, node: Node) -> Node:
        if node.left == None and node.right == None:
            return node
        
        if not node.Left:
            return _find_bottom(node.right)
        else:
            return _find_bottom(node.left)


    def head(self) -> Node:
        if not self.left and not self.right:
            return self.root
        else:
            return _find_bottom(self.root)

def test():


if __name__ == "__main__":
    test()