def lev(a,b):
    global kutsujenmaara
    kutsujenmaara += 1

    if len(a) == 0:
        return len(b)
    if len(b) == 0:
        return len(a)
    if a[0] == b[0]:
        return lev(a[1:], b[1:])
    return 1 + min(lev(a[1:], b), lev(a,b[1:]), lev(a[1:], b[1:]))

# muokkaus etäisyys - Levensteinin etäisyys
def lev_cache(a,b, cache: dict):
    global kutsujenmaara
    kutsujenmaara += 1

    # memoisaatio
    if (a, b) in cache:
        return cache[(a,b)]

    if len(a) == 0:
        return len(b)
    if len(b) == 0:
        return len(a)

    if a[0] == b[0]:
        return lev_cache(a[1:], b[1:], cache)
    else:
        tulos = 1 + min(lev_cache(a[1:], b, cache), lev_cache(a,b[1:], cache), lev_cache(a[1:], b[1:], cache))
    
    cache[(a,b)] = tulos
    return tulos

# cache
gcache = dict()
kutsujenmaara = 0

print(lev_cache("ohjelmointi", "programming", gcache))
print(kutsujenmaara)

kutsujenmaara = 0
print(lev("ohjelmointi", "programming"))
print(kutsujenmaara)


"""
Nopea:
Etäisyys: 9
Rekursiot n: 339

Hidas:
Etäisyys: 9
Reikursiot n: 18567307
"""