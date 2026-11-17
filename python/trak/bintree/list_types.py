class list_primitive:
    def __init__(self):
        self.stack = []
    def isEmpty(self):
        return len(self.stack) == 0
# LIFO stack objekti
# O(1)
class sstack(list_primitive):
    def push(self, obj):
        self.stack.append(obj)

    def pop(self):
        if(self.isEmpty()):
            return 0
        return self.stack.pop()

    def peek(self):
        if(self.isEmpty()):
            return 0
        return self.stack[-1]

# FIFO que objekti
# O(1)
class qqueue(sstack):
    def push(self, obj):
        self.stack.insert(0, obj)
    def pop(self):
        self.stack.pop(0)
    def peek(self):
        if(self.isEmpty()):
            return 0
        return self.stack[0]

