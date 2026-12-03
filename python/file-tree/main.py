from enum import Enum

class FileType(Enum):
    FILE = 1
    FOLDER = 2

class FilePermissions(Enum):
    READ = 1
    WRITE = 2
    EXECUTE = 3
    ROOT = 5
    MODIFIABLE = 6
    HIDDEN = 7

class FileSystem:
    def __init__(self):
        self.root = Folder("root") 

def bin_walk(folder, depth=0):
    if folder.type != FileType.FOLDER:
        return 
    for child in folder.children:
        # printing logic
        if depth == 0:
            print(child)
        else:
            print("-"*depth + f"{child}")
        if child.type == FileType.FOLDER:
            depth += 1
            bin_walk(child, depth)

def find(folder, name):
    if folder.type != FileType.FOLDER:
        return None
    for child in folder.children:
        if child.name == name:
            return child
        if child.type == FileType.FOLDER:
            result = find(child, name)
            if result is not None:
                return result
    return None
class Node:
    def __init__(self, data):
        self.data = data
        self.children = []

class Object(Node):
    def __init__(self, name, type):
        self.name = name
        self.type: FileType = type
    def __str__(self):
        return f"{self.name} ({self.type.name})"
    def __repr__(self):
        return f"{self.name} ({self.type.name})"
class File(Object):
    def __init__(self, name):
        super().__init__(name, FileType.FILE)
class Folder(Object):
    def __init__(self, name):
        super().__init__(name, FileType.FOLDER)
        self.children = []
    def add_child(self, child):
        if child == None:
            return 
        self.children.append(child)
    def get_child(self, name):
        for child in self.children:
            if child.name == name:
                return child
        return None


def create_testroot():
    root = Folder("root")
    File1 = File("file1.txt")
    root.add_child(File1)
    File2 = File("file1.txt")
    root.add_child(File2)
    root.add_child(Folder("folder1"))
    folder1 = root.get_child("folder1")

    if folder1:
        folder1.add_child(File("file2.txt"))
        folder1.add_child(File("file3.txt"))
        folder1.add_child(Folder("folder2"))    
        folder1.add_child(Folder("folder3"))
        folder2 = folder1.get_child("folder2")
        folder3 = folder1.get_child("folder3")
        if folder2:
            folder2.add_child(File("file4.txt"))
        if folder3:
            folder3.add_child(File("file5.txt"))
            folder3.add_child(Folder("folder4"))
            folder4 = folder3.get_child("folder4")
            if folder4:
                folder4.add_child(File("file6.txt"))
    return root

if __name__ == "__main__":
    root = create_testroot()
    bin_walk(root)
