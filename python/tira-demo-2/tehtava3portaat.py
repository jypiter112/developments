def laske(n: int) -> int:
    if n == 0:
        return 1
    if n < 0:
        return 0
    print("n: " + str(n))
    return laske(n-1) + laske(n-2)

if __name__ == "__main__":
    n = 4
    print(f"{n} porrasta: {laske(n)}")