VOKAALIT = ('a','e','i','u','y','o')
def poista_vokaalit(str: str) -> str:
    for c in str.lower():
        if c in VOKAALIT:
            str = str.replace(c, "")
    return str


print(poista_vokaalit("Vokaalit"))