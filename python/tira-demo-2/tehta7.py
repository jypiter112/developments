# T(1) = 1
# T(n) = 2*T(n-1)+5

def rekursio(n):
    if n == 1:
        return 1
    return 2*rekursio(n - 1) + 5

print(rekursio(1))