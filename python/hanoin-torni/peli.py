#!/usr/bin/env python3
"""Hanoin tornit -peli terminaalissa.

Siirrä kaikki kiekot tangosta A tankoon C. Isomman kiekon päälle ei saa
laittaa pienempää. Siirrot kirjoitetaan muodossa "AC" (A:sta C:hen).
Komennot: q = lopeta, r = aloita alusta, h = vihje (ratkaisun seuraava siirto).
"""

from ast import Global
import sys

TANGOT = "ABC"


def uusi_peli(n):
    return {"A": list(range(n, 0, -1)), "B": [], "C": []}


def piirra(tangot, n):
    leveys = 2 * n + 1
    rivit = []
    for taso in range(n - 1, -1, -1):
        osat = []
        for t in TANGOT:
            pino = tangot[t]
            if taso < len(pino):
                k = pino[taso]
                kiekko = "=" * (2 * k - 1)
                osat.append(kiekko.center(leveys))
            else:
                osat.append("|".center(leveys))
        rivit.append("  ".join(osat))
    pohja = "  ".join("#" * leveys for _ in TANGOT)
    nimet = "  ".join(t.center(leveys) for t in TANGOT)
    return "\n".join(rivit + [pohja, nimet])


def sallittu(tangot, mista, minne):
    if mista == minne or not tangot[mista]:
        return False
    if tangot[minne] and tangot[minne][-1] < tangot[mista][-1]:
        return False
    return True


def ratkaisu(n, a="A", b="B", c="C"):
    """Generoi optimaalisen ratkaisun siirrot (mista, minne)."""
    if n == 0:
        return
    yield from ratkaisu(n - 1, a, c, b)
    yield (a, c)
    yield from ratkaisu(n - 1, b, a, c)


def vihje(tangot, n):
    """Seuraava optimaalinen siirto nykytilasta (laskee tilasta uudelleen
    BFS:llä, jotta toimii myös pelaajan omien siirtojen jälkeen)."""
    from collections import deque

    def avain(t):
        return tuple(tuple(t[x]) for x in TANGOT)

    alku = avain(tangot)
    maali = (tuple(), tuple(), tuple(range(n, 0, -1)))
    jono = deque([(alku, None)])
    edellinen = {alku: None}
    while jono:
        tila, _ = jono.popleft()
        if tila == maali:
            break
        for i, m in enumerate(TANGOT):
            for j, k in enumerate(TANGOT):
                if i == j or not tila[i]:
                    continue
                if tila[j] and tila[j][-1] < tila[i][-1]:
                    continue
                uusi = [list(x) for x in tila]
                uusi[j].append(uusi[i].pop())
                uusi = tuple(tuple(x) for x in uusi)
                if uusi not in edellinen:
                    edellinen[uusi] = (tila, m + k)
                    jono.append((uusi, None))
    tila = maali
    siirto = None
    while edellinen.get(tila):
        tila, siirto = edellinen[tila]
    return siirto


def kysy_kiekot():
    while True:
        s = input("Montako kiekkoa (3-8)? [3] ").strip()
        if s == "":
            return 3
        if s.isdigit() and 3 <= int(s) <= 8:
            return int(s)
        print("Anna luku väliltä 3-8.")

def siirra(tangot, mista, minne):
    

def pelaa():
    print(__doc__)
    # n = kysy_kiekot()
    n = 5
    tangot = uusi_peli(n)
    siirrot = 0
    paras = 2**n - 1

    while True:
        print()
        print(piirra(tangot, n))
        print(f"\nSiirtoja: {siirrot}  (vähimmäismäärä: {paras})")

        if len(tangot["C"]) == n:
            print("\nVoitit pelin!")
            if siirrot == paras:
                print("Täydellinen suoritus – optimaalinen ratkaisu!")
            else:
                print(f"Ratkaisit {siirrot} siirrolla, optimi olisi {paras}.")
            return

        try:
            syote = input("Siirto (esim. AC, h=vihje, r=alusta, q=lopeta): ")
        except (EOFError, KeyboardInterrupt):
            print()
            return
        syote = syote.strip().upper()

        if syote == "Q":
            print("Peli lopetettu.")
            return
        if syote == "R":
            tangot, siirrot = uusi_peli(n), 0
            continue
        if syote == "H":
            print("Vihje:", vihje(tangot, n))
            continue
        if len(syote) != 2 or syote[0] not in TANGOT or syote[1] not in TANGOT:
            print("Virheellinen syöte. Kirjoita esim. AC.")
            continue

        mista, minne = syote
        
        if not sallittu(tangot, mista, minne):
            print("Siirto ei ole sallittu!")
            continue

        tangot[minne].append(tangot[mista].pop())
        siirrot += 1


if __name__ == "__main__":
    try:
        pelaa()
    except KeyboardInterrupt:
        sys.exit(0)