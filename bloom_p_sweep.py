"""Group 22 - Lab 3 Exercise 3 Q3: measured vs target false-positive rate.
Uses the unmodified BloomFilter class from BloomFilterPasswordTest.py."""
import ast, math, random, string, csv
import matplotlib
matplotlib.use("Agg")                      # save to file, no Qt window
import matplotlib.pyplot as plt

# Load only the BloomFilter class from the instructor's script
src = open("BloomFilterPasswordTest.py").read()
tree = ast.parse(src)
cls = [n for n in tree.body if isinstance(n, ast.ClassDef) and n.name == "BloomFilter"]
ns = {}
exec("import math, mmh3\nfrom bitarray import bitarray", ns)
exec(compile(ast.Module(body=cls, type_ignores=[]), "BloomFilter", "exec"), ns)
BloomFilter = ns["BloomFilter"]

with open("KnownPasswords.txt") as f:
    known = f.read().splitlines()
known_set, n = set(known), len(known)

random.seed(22)
alphabet = string.ascii_letters + string.digits
tests = []
while len(tests) < 20000:
    s = "".join(random.choices(alphabet, k=12))
    if s not in known_set:
        tests.append(s)

ps = [0.001, 0.002, 0.005, 0.01, 0.02, 0.05, 0.1, 0.2, 0.3, 0.4,
      0.49, 0.5, 0.7, 0.9, 0.99, 1.0, 0.0, 2.0]
rows = []
print(f"n = {n} passwords, {len(tests)} unknown test strings\n")
print(f"{'p':>6} {'m':>5} {'k':>3} {'bits set':>9} {'theory FP':>10} {'measured FP':>12}  note")
for p in ps:
    try:
        bf = BloomFilter(n, p)
    except Exception as e:
        print(f"{p:>6} {'-':>5} {'-':>3} {'-':>9} {'-':>10} {'-':>12}  CRASH: {type(e).__name__}: {e}")
        continue
    for w in known:
        bf.add(w)
    m, k = bf.size, bf.hash_count
    fill = bf.bit_array.count(1) / m if m else 0.0
    theory = (1 - math.exp(-k * n / m)) ** k if m else 1.0
    fp = sum(bf.check(t) for t in tests) / len(tests)
    tp = sum(bf.check(w) for w in known) / n          # should always be 1.0
    note = "k=0 -> accepts everything" if k == 0 else ""
    if tp < 1: note += " FALSE NEGATIVE!"
    print(f"{p:>6} {m:>5} {k:>3} {fill:>9.1%} {theory:>10.4f} {fp:>12.4f}  {note}")
    rows.append((p, m, k, fill, theory, fp))

with open("p_sweep.csv", "w", newline="") as f:
    w = csv.writer(f)
    w.writerow(["target_p", "m_bits", "k_hashes", "fill_ratio", "theory_fp", "measured_fp"])
    w.writerows(rows)

x = [r[0] for r in rows]
plt.figure(figsize=(7, 4.5))
plt.plot([0.001, 1], [0.001, 1], "k--", label="ideal: measured = target p")
plt.plot(x, [r[4] for r in rows], "s-", label="theory with the code's m, k")
plt.plot(x, [r[5] for r in rows], "o-", label="measured (20,000 unknown strings)")
plt.xscale("log"); plt.yscale("log")
plt.xlabel("target false-positive probability p (line 106)")
plt.ylabel("false-positive rate")
plt.title(f"Bloom filter p sweep, n = {n} (Group 22)")
plt.axvspan(0.5, 1, color="red", alpha=0.1, label="k = 0 region (p >= 0.5)")
plt.grid(True, which="both", alpha=0.3); plt.legend(fontsize=8); plt.tight_layout()
plt.savefig("p_sweep.png", dpi=200)
print("\nSaved p_sweep.png and p_sweep.csv")
