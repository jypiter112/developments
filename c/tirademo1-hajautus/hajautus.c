#include <stdio.h>
#include <string.h>

#define TAULUN_KOKO 35

/* Hajautusfunktio kurssikoodeille.
 * h = (n + 18 * c) mod 35, missä
 *   n = koodin neljä viimeistä merkkiä kokonaislukuna
 *   c = koodin ensimmäisen merkin ASCII-arvo
 * Palauttaa indeksin 0..34, tai -1 jos koodi on liian lyhyt. */
int hajautus(const char *koodi) {
  size_t pituus = strlen(koodi);
  if (pituus < 5)
    return -1;

  int n = 0;
  for (size_t i = pituus - 4; i < pituus; i++)
    n = n * 10 + (koodi[i] - '0');

  int c = (char)koodi[0];
  return (n + 18 * c) % TAULUN_KOKO;
}

int main(void) {
  const char *kurssit[][2] = {
      {"DTEK2074", "Tietotekniikan laboratoriot"},
      {"TKO_7098", "Johdatus tietotekniikkaan"},
      {"TKO_2113", "Tietokantojen perusteet"},
      {"DTEK2071", "Kyberturvallisuusteknologia"},
      {"DTEK0062", "Elektroniikan perusteet"},
      {"TKO_2005", "Olio-ohjelmoinnin perusteet"},
      {"DTEK0096", "Tietoverkkotekniikat"},
      {"TKO_3107", "Tietorakenteet ja algoritmit"},
      {"DTEK0074", "Sulautettujen järjestelmien ohjelmointi"},
      {"DTEK0066", "Olio-ohjelmoinnin jatkokurssi"},
      {"DTEK2085", "Tietokonearkkitehtuuri ja käyttöjärjestelmät"},
      {"DTEK2072", "Web-ohjelmointi"},
      {"TKO_8001", "Tekoälyn menetelmät"},
      {"DTEK2073", "Digitaalinen tietoliikenne"},
      {"DTEK2088", "Hajautetut ohjelmistojärjestelmät"},
      {"DTEK0094", "Ohjelmistotuotannon peruskurssi"},
      {"DTEK2076", "Kandidaatintutkielma, tietotekniikka"},
      {"TTDK1302", "TkK-tutkinnon kypsyysnäyte kirjoituskokeena"},
      {"DTEK2078", "Tutkielmaseminaari, Tietotekniikan laitos"},
  };
  int maara = sizeof(kurssit) / sizeof(kurssit[0]);

  const char *taulu[TAULUN_KOKO] = {0};
  int ok = 1;

  for (int i = 0; i < maara; i++) {
    int idx = hajautus(kurssit[i][0]);
    if (taulu[idx] != NULL) {
      printf("Törmäys indeksissä %d: %s\n", idx, kurssit[i][0]);
      ok = 0;
    }
    taulu[idx] = kurssit[i][1];
  }

  printf(ok ? "Ei törmäyksiä.\n\n" : "Törmäyksiä löytyi!\n\n");

  /* Haku koodilla */
  const char *haku = "TKO_2113";
  printf("%s -> %s\n", haku, taulu[hajautus(haku)]);
  return 0;
}
