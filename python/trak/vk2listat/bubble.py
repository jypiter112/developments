import random


def bubbleSort(arr):
    n = len(arr)
    # Traverse through all array elements
    for i in range(n):
        swapped = False
        # Last i elements are already in place
        for j in range(0, n-i-1):
            # Traverse the array from 0 to n-i-1
            # Swap if the element found is greater
            # than the next element
            if arr[j] > arr[j+1]:
                arr[j], arr[j+1] = arr[j+1], arr[j]
                swapped = True
        if (swapped == False):
            break

def mergeSort(arr):

if __name__ == "__main__":
    try:
        # listan koko
        n = 50
        lista = random.sample(range(0, 999), n)
        print(f"Lajittelematon lista\n{lista}\n")
        bubbleSort(lista)
        print(f"Lajitelut lista\n{lista}\n")
    except KeyboardInterrupt:
        pass