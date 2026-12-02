import numpy as np
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
from itertools import combinations

funcs = {
    "A": lambda n: 30 * n + 600,
    "B": lambda n: 50 * n**2 + n + 5,
    "C": lambda n: np.log2(n) + 4000,
    "D": lambda n: 2 * n**3 + 100,
}
labels = {
    "A": "T_A(n) = 30n + 600",
    "B": "T_B(n) = 50n² + n + 5",
    "C": "T_C(n) = log₂(n) + 4000",
    "D": "T_D(n) = 2n³ + 100",
}
colors = {"A": "tab:blue", "B": "tab:orange", "C": "tab:green", "D": "tab:red"}

N_MAX = 150
n = np.linspace(1, N_MAX, 20000)


def bisect(f, lo, hi, iters=80):
    for _ in range(iters):
        mid = (lo + hi) / 2
        if np.sign(f(lo)) == np.sign(f(mid)):
            lo = mid
        else:
            hi = mid
    return (lo + hi) / 2


# Etsitään kaikki leikkauspisteet (sama arvo samalla syötteellä)
crossings = []
for a, b in combinations(funcs, 2):
    diff = funcs[a](n) - funcs[b](n)
    idx = np.where(np.sign(diff[:-1]) != np.sign(diff[1:]))[0]
    for i in idx:
        x = bisect(lambda t: funcs[a](t) - funcs[b](t), n[i], n[i + 1])
        crossings.append((a, b, x, funcs[a](x)))

fig, ax = plt.subplots(figsize=(11, 7))
for k, f in funcs.items():
    ax.plot(n, f(n), color=colors[k], lw=2, label=labels[k])

for a, b, x, y in crossings:
    ax.plot(x, y, "ko", ms=6, zorder=5)
    ax.annotate(f"{a}={b}\nn≈{x:.1f}", (x, y), textcoords="offset points",
                xytext=(6, 8), fontsize=8)

# Piste, jonka jälkeen D on pysyvästi suurin (nopeimmin kasvava)
vals = np.vstack([f(n) for f in funcs.values()])
keys = list(funcs)
winner = np.array(keys)[vals.argmax(axis=0)]
not_d = np.where(winner != "D")[0]
x_d = n[not_d[-1] + 1]
ax.axvline(x_d, color="tab:red", ls="--", alpha=0.6)
ax.text(x_d, 1.3, f"  n ≈ {x_d:.1f}: T_D ylittää kaikki\n  ja kasvaa nopeimmin",
        color="tab:red", fontsize=9, va="bottom")

ax.set_yscale("log")
ax.set_xlabel("n (syötteen koko)")
ax.set_ylabel("T(n) (log-asteikko)")
ax.set_title("Algoritmien suoritusaikojen vertailu")
ax.set_ylim(1, 1e7)
ax.grid(True, which="both", alpha=0.3)
ax.legend(loc="upper left")
plt.tight_layout()
plt.savefig("kuvaaja.png", dpi=150)

print("Leikkauspisteet (sama arvo):")
for a, b, x, y in sorted(crossings, key=lambda c: c[2]):
    print(f"  T_{a} = T_{b} kun n ≈ {x:.2f} (arvo ≈ {y:.0f})")
print(f"T_D on suurin kaikilla n > {x_d:.2f}")
