def T(n):
    if n == 1:
        return 1
    return T(n-1)+1
for i in range(1, 10):
    print(i, T(i))