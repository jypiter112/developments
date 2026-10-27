import random, sys

def binary_search(sorted_list, target) -> int:
    result = 0
    minn = 0
    maxx = len(sorted_list) -1
    value = -1 
    loops = 0

    while minn <= maxx or value != target:
        loops += 1
        index = (minn + maxx) // 2
        value = sorted_list[index]
        if value == target:
            print(f"\nArvausten määrä: {loops}")
            return value
        if value < target:
            minn = index + 1
        else:
            maxx = index - 1
    return value


if __name__ == "__main__":
    if len(sys.argv) < 2:
        print("Anna maksimi <argv 1>")
        exit(-1)
    maxx = sys.argv[1]

    print(f"Arvaa luku väliltä 1-{maxx}")
    n = random.randint(1, int(maxx))
    t_arr = range(1, int(maxx))
    # perform search
    ret = binary_search(t_arr, n)
    if(ret != n):
        print("Jotain meni pieleen, arvo: ", n)
        exit(-2)
    else:
        print(f"löydetty arvo:{ret}\nkohde:{n}")
