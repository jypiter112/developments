def read_f(f: str) -> list:
    with open(f, "r") as file:
        return [int(line.strip()) for line in file.readlines()]

# palauttaa [indexin, arvausmäärän]
def binary_search(sorted_list, target) -> list:
    result = 0
    minn = 0
    maxx = len(sorted_list) -1
    value = -1 
    arvaus = 0

    while minn <= maxx:
        arvaus += 1
        index = (minn + maxx) // 2
        value = sorted_list[index]
        if value == target:
            return [index, arvaus]
        if value < target:
            minn = index + 1
        else:
            maxx = index - 1
    return [-1, arvaus]

if __name__ == "__main__":
    file_name = "puolitus.txt"
    #targets = [1169040,26946,19069660,1612159,19069659,9534829,9569363] 
    targets = [5018195,26946,1612159,312623,2509083,9534829,9569363]
    
    puolitustxt_luvut = read_f(file_name)

    #puolitustxt_luvut = [1, 2, 4, 5, 10, 18, 23, 54, 77, 79, 99, 400]
    #targets = [5,99,78]

    # lista on järjesstetty, joten ei tarvita järjestelijää

    for target in targets:
        res = binary_search(puolitustxt_luvut, target)
        print(f"{target} : {res[1]}")
