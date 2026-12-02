"""Three readings of the same four quoted prices, and what each says the bill is.

A quote listing a price "at 5,000 / 20,000 / 100,000 / 2,000,000" can mean:

  SMOOTH   the price is a continuous function of N; the four points sample it.
           -> bill = F + c*N, the fit already in docs/19.
  FLAT     the listed price is the rate for the whole order once you reach that size
           (a lookup table). -> bill = N * rate(band containing N).
  PROGRESSIVE each band's variants are charged at that band's rate, like tax brackets.
           -> bill = sum over bands.

All three agree at the four quoted sizes. Between them they disagree by more than 2x, and the
choice decides what the 65,536 library already ordered actually cost.
"""
TIERS = [(5_000, 11.0), (20_000, 3.2), (100_000, 1.0), (2_000_000, 0.51)]
F, C = 54_000, 0.48


def smooth(n):
    return F + C * n


def flat_rate(n):
    """The rate of the largest tier whose size is <= n (below the first tier: undefined)."""
    r = None
    for size, rate in TIERS:
        if n >= size:
            r = rate
    return None if r is None else n * r


def progressive(n):
    """Each band charged at its own rate, bands running from one listed size to the next."""
    total, prev = 0.0, 0
    for size, rate in TIERS:
        if n <= prev:
            break
        take = min(n, size) - prev
        total += take * rate
        prev = size
    if n > TIERS[-1][0]:
        total += (n - TIERS[-1][0]) * TIERS[-1][1]
    return total


print(f"{'N':>10s} {'smooth':>12s} {'flat rate':>12s} {'progressive':>12s}   note")
marks = [5_000, 5_818, 10_000, 19_999, 20_000, 31_250, 65_536, 99_999, 100_000,
         1_020_000, 1_999_999, 2_000_000]
for n in marks:
    f = flat_rate(n)
    print(f"{n:>10,} {smooth(n):>12,.0f} {('n/a' if f is None else f'{f:,.0f}'):>12s} "
          f"{progressive(n):>12,.0f}")

print("\n--- under FLAT RATE the bill is NOT monotonic: where does ordering MORE cost LESS? ---")
for (lo_size, lo_rate), (hi_size, hi_rate) in zip(TIERS, TIERS[1:]):
    be = hi_size * hi_rate / lo_rate
    print(f"  in the {lo_size:,}-{hi_size:,} band at EUR {lo_rate}/dp: ordering {hi_size:,} at "
          f"EUR {hi_rate}/dp costs {hi_size*hi_rate:,.0f} EUR,")
    print(f"    which equals {lo_rate} x {be:,.0f}. So ANY order above {be:,.0f} variants should "
          f"be placed as {hi_size:,} instead.")

print("\n--- what the 65,536 already ordered costs under each reading ---")
n = 65_536
f = flat_rate(n)
print(f"  smooth       {smooth(n):>10,.0f} EUR   ({smooth(n)/n:5.2f} EUR/dp)")
print(f"  flat rate    {f:>10,.0f} EUR   ({f/n:5.2f} EUR/dp)   <- the 20k-100k band, EUR 3.20")
print(f"  progressive  {progressive(n):>10,.0f} EUR   ({progressive(n)/n:5.2f} EUR/dp)")
print(f"\n  for comparison, ordering 100,000 instead: "
      f"{flat_rate(100_000):,.0f} EUR flat / {smooth(100_000):,.0f} EUR smooth")
print(f"  -> under FLAT RATE, 100,000 variants cost "
      f"{(f - flat_rate(100_000)):,.0f} EUR LESS than the 65,536 ordered, and give 1.5x the data.")

print("\n--- the only library sizes worth ordering, if FLAT RATE holds ---")
print("  ", ", ".join(f"{s:,}" for s, _ in TIERS), "- everything between is dominated.")
