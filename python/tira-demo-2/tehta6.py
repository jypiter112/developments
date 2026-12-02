from itertools import dropwhile

max_nopat = 30 # global
min_nopat = 25 # global
vaikeus_kesk = 3.7 # global


class kurssi:
    def __init__(self, nimi, nopat, vaikeus):
        self.nimi: str = nimi
        self.nopat: int = nopat
        self.vaikeus: int = vaikeus
    def __str__(self) -> str:
        return f"{self.nimi}: {self.nopat} op, vaikeus {self.vaikeus}"
    def __repr__(self) -> str:
        return f"{self.nimi}: {self.nopat} op, vaikeus {self.vaikeus}"
class ohjelma:
    def __init__(self):
        self.txt_path: str = "kurssit.txt"
        # luetaan riveiksi kurssit str;int;int
        parsedlines = self.lue_kurssit(self.txt_path)
        # tehdään lista kurssi luokkia
        self.kurssi_lista: list(kurssi) = self.lines_to_kurssilista(parsedlines)

    def parse_kurssi(self, line: list) -> kurssi:
        kurssin_nimi = line[0]
        kurssin_nopat = int(line[1])
        kurssin_vaikeus = float(line[2])

        # palautetaan kurssi luokkana
        return kurssi(kurssin_nimi, kurssin_nopat, kurssin_vaikeus)

    def lines_to_kurssilista(self, raw: str) -> list(kurssi):
        kurssi_lista = []
        # tarkastetaan line by line kurssit ja asetellaan ne
        for line in raw:
            kurssi_splits = line.split(";")
            # lisataan kurssi listalle kurssi luokkana
            lisattava_kurssi = self.parse_kurssi(kurssi_splits)
            kurssi_lista.append(lisattava_kurssi)
        return kurssi_lista

    def is_valid(self, line):
        parts = line.strip().split(";")
        if len(parts) != 3:
            return False
        name, a, b = parts
        if not name:
            return False
        try:
            int(a)
            int(b)
        except ValueError:
            return False
        return True

    # palauttaa vain validit linet
    def lue_kurssit(self, path: str) -> list:
        raw = []
        with open(path) as f:
            raw = f.readlines()
        if len(raw) == 0:
            return raw
        # poista komentit eli # alkavat ja ei str;int;int muotoa seuraavat
        parsed = list(dropwhile(lambda s: s.lstrip().startswith("#"), raw))
        parsed = [s for s in parsed if self.is_valid(s)]
        return parsed

def valitse_kurssit(i: int, kurssi_list, valitut_kurssit, func):
    nopat = sum(k.nopat for k in valitut_kurssit)

    # tarkistetaan että
    if nopat > max_nopat:
        return

    if i == len(kurssi_list):
        if min_nopat <= nopat <= max_nopat:
            vaikues_ka = sum(k.vaikeus for k in valitut_kurssit) / len(valitut_kurssit)
            if vaikues_ka <= vaikeus_kesk:
                func(valitut_kurssit)
        return
    
    # A. ei lisätä kurssia
    valitse_kurssit(i + 1, kurssi_list, valitut_kurssit, func)
    
    # B. lisätään kurssi
    valitut_kurssit.append(kurssi_list[i])
    valitse_kurssit(i + 1, kurssi_list, valitut_kurssit, func)
    valitut_kurssit.pop() # poistetaan päältä (eli ns backtrack tapahtuu tässä)

if __name__ == "__main__":
    kurssit = ohjelma()

    i = 0
    valitut_kurssit: list(kurssi) = []
    valitse_kurssit(i, kurssit.kurssi_lista, valitut_kurssit, print)