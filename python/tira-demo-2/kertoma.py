def kertoma(n: int) -> int:
    if n == 0:
        return 1
    if n == 1:
        return n
    return n * (n-1)

def kertoma_2(n: int) -> int:
    if n == 0 or n == 1:
        n == 1
    while n > 0:
        n *= (n - 1)
        n -= 1
    return n
print(kertoma(3))
print(kertoma_2(3))