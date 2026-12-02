def factorize(n, cache: dict):
    # jos n cachissa niin suora palautus toki
    if n in cache:
        return cache[n]
    
    # ei alkuetekijöitä
    if n <= 1:
        return []

    factors = []    
    current = 2
    N = n
    
    while current <= n and n > 1:
        # tarkistetaan aina onko n cahchissa
        if n in cache:
            return cache[n].copy()
        # muuten jatkuu normaalisti
        if n % current == 0:
            factors.append(current)
            n = n // current
            current = 2
        else:
            current += 1

    # tallennetaan N kohtaan cacheen
    cache[N] = factors.copy()
    return factors

cache = {}

# tastaus
print(factorize(60, cache))
print(factorize(120, cache))
print(factorize(15, cache))
print(factorize(30, cache))
print(factorize(190, cache))