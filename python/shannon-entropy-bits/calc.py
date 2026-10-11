import math
import sys

def read_file(fp):
    contents = ""
    with open(fp, "r") as file:
        contents = file.read()
    return contents

def calc_entropy(data):
    """Calculate shannon entropy of a given data string."""
    if not data:
        return 0.0
    
    # Calculate frequency of each character in the data
    freq = {}
    for char in data:
        if char in freq:
            freq[char] += 1
        else:
            freq[char] = 1

    # Calculate entropy
    # Analyzed at the byte level
    entropy = 0.0
    length = len(data)
    for count in freq.values():
        p_i = count / length
        entropy -= p_i * math.log2(p_i)

    return entropy

if __name__ == "__main__":
    if len(sys.argv) < 2:
        print("Calculates the shannon entropy of a given file")
        print(f"Usage: {sys.argv[0]} <filepath>")
    else:
        data = sys.argv[1]
        entropy = calc_entropy(data)
        print(f"{entropy}")
