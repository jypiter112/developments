import sys
def my_hash(text: str) -> int:
    """Copy of java's String.hashCode() method in python"""
    h = 0
    for char in text:
        h = (31 * h + ord(char)) & 0xFFFFFFFF
    return h if h < 2**31 else h - 2**32

if __name__ == "__main__":
    if len(sys.argv) != 2:
        print("Usage: python myhash.py <text>")
        sys.exit(1)
    text = sys.argv[1]
    print(my_hash(text))

