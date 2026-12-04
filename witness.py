#!/usr/bin/env python3
"""Independent witness for the capacity scaling law; fails on a no-growth system."""
import sys
import run as R

def measure(broken=False):
    R.CAPS = [64, 160, 256]
    orig = R.add
    if broken:
        R.add = lambda *a, **k: None
    try:
        _, rep = R.run_seed(7, 40)
    finally:
        R.add = orig
    return rep

def main():
    real = measure(); r = real["rates"]
    ok_real = r["160"]["ADMIT"] >= 0.95 and r["256"]["GROW"] >= 0.95 and r["64"]["ADMIT"] <= 0.10
    print(f"real: ADMIT160={r['160']['ADMIT']:.3f} GROW256={r['256']['GROW']:.3f} ADMIT64={r['64']['ADMIT']:.3f}")
    broken = measure(broken=True); b = broken["rates"]
    ok_broken = b["160"]["ADMIT"] < 0.95 and b["256"]["GROW"] < 0.95
    print(f"broken (no growth): ADMIT160={b['160']['ADMIT']:.3f} GROW256={b['256']['GROW']:.3f}")
    ok = ok_real and ok_broken
    print("PASS" if ok else "FAIL")
    return 0 if ok else 1

if __name__ == "__main__":
    sys.exit(main())
