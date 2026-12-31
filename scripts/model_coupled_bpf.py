"""Offline 50-ohm two-resonator BPF design; no instrument or hardware access.

Requires Python 3, numpy and scipy. Optional --out produces CSV and an SVG
(requires matplotlib). Values are ideal-model candidates, not a validated BOM.
"""
import argparse
import csv
from pathlib import Path

import numpy as np
from scipy.optimize import least_squares

R0 = 50.0
FBW = 0.05
DESIGNS = ((5e6, 1e-6), (30e6, 180e-9))


def sparams(f, inductance, caps_pf, coil_q=np.inf):
    """ABCD cascade: series Ce, shunt L||Cr, series Ck, shunt L||Cr, series Ce.
    Model coil loss as series resistance omega*L/Q; no parasitic reactances,
    capacitor ESR, PCB coupling, or source/termination mismatch.
    """
    w = 2 * np.pi * f
    ce, ck, cr = np.asarray(caps_pf) * 1e-12

    def series(c):
        return np.array([[1, 1 / (1j * w * c)], [0, 1]], complex)

    y = 1 / (w * inductance / coil_q + 1j * w * inductance) + 1j * w * cr
    shunt = np.array([[1, 0], [y, 1]], complex)
    a, b, c, d = (series(ce) @ shunt @ series(ck) @ shunt @ series(ce)).ravel()
    den = a + b / R0 + c * R0 + d
    return 2 / den, (a + b / R0 - c * R0 - d) / den


def db(x):
    return 20 * np.log10(max(abs(x), 1e-300))


def design(f0, inductance):
    w = 2 * np.pi * f0
    ctotal = 1 / (w*w*inductance)
    qext = np.sqrt(2) / FBW
    x = np.sqrt(R0 / (w * ctotal / qext) - R0**2)
    ce = 1 / (w*x)
    ck = FBW * ctotal / np.sqrt(2)
    cr = ctotal - ck - x / (R0**2 + x*x) / w
    f1 = f0 * (np.sqrt(1 + FBW**2/4) - FBW/2)
    f2 = f0 * (np.sqrt(1 + FBW**2/4) + FBW/2)

    def residual(log_caps):
        p = np.exp(log_caps)
        _, r = sparams(f0, inductance, p)
        return [r.real, r.imag,
                abs(sparams(f1, inductance, p)[0]) - 1/np.sqrt(2),
                abs(sparams(f2, inductance, p)[0]) - 1/np.sqrt(2)]

    fit = least_squares(residual, np.log(np.array([ce, ck, cr])*1e12),
                        xtol=1e-13, gtol=1e-13, ftol=1e-13)
    caps = np.exp(fit.x)
    if not fit.success or np.max(np.abs(residual(fit.x))) > 1e-8:
        raise RuntimeError("Design constraints not met")
    if not np.isclose((f2-f1)/f0, FBW):
        raise RuntimeError("Incorrect edge bandwidth")
    # Lossless two-port power conservation at several frequencies.
    for f in (f1, f0, f2, 2*f0, 3*f0):
        t, r = sparams(f, inductance, caps)
        if not np.isclose(abs(t)**2 + abs(r)**2, 1, atol=1e-10):
            raise RuntimeError("Lossless power check failed")
    return caps, f1, f2


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--out", type=Path)
    args = parser.parse_args()
    rows = []
    if args.out:
        import matplotlib.pyplot as plt
        args.out.mkdir(parents=True, exist_ok=True)
        fig, axes = plt.subplots(2, 2, figsize=(10, 7), layout="constrained")
    for i, (f0, inductance) in enumerate(DESIGNS):
        caps, f1, f2 = design(f0, inductance)
        print(f"{f0/1e6:g} MHz: L={inductance*1e6:.6f} uH, "
              f"Ce,Ck,Cr={caps.tolist()} pF; edges={f1/1e6:.6f}, {f2/1e6:.6f} MHz")
        for q in (np.inf, 100, 50):
            centre = db(sparams(f0, inductance, caps, q)[0])
            h2 = db(sparams(2*f0, inductance, caps, q)[0])
            h3 = db(sparams(3*f0, inductance, caps, q)[0])
            print(f"  coil Q={q}: S21(f0)={centre:.3f} dB, H2 rejection={centre-h2:.3f} dB")
            rows.append([f0, f1, f2, inductance, *caps, q, centre, h2, h3, centre-h2])
            if args.out:
                label = "Ideal coils" if np.isinf(q) else f"Coil Q={q}"
                for ax, band in zip(axes[i], ((0.85,1.15),(0.1,3.0))):
                    f = np.linspace(band[0]*f0, band[1]*f0, 1001)
                    y = [db(sparams(x, inductance, caps, q)[0]) for x in f]
                    ax.plot(f/1e6, y, label=label)
        if args.out:
            for ax, title in zip(axes[i], ("Passband detail", "Fundamental and harmonics")):
                ax.set(title=f"{f0/1e6:g} MHz — {title}", xlabel="Frequency (MHz)", ylabel="S21 (dB)")
                ax.axvline(f0/1e6, color="gray", linestyle=":", linewidth=1)
                ax.grid(alpha=0.25)
            axes[i,0].axvline(f1/1e6,color="gray",linestyle="--",linewidth=0.8)
            axes[i,0].axvline(f2/1e6,color="gray",linestyle="--",linewidth=0.8)
            axes[i,1].axvline(2*f0/1e6,color="gray",linestyle="--",linewidth=0.8)
    if args.out:
        axes[0,0].legend(fontsize=8)
        fig.suptitle("Calculated 50-ohm coupled-resonator BPF — NOT measured hardware")
        fig.savefig(args.out/"model_response.svg", format="svg")
        with (args.out/"model_summary.csv").open("w",newline="") as out:
            writer = csv.writer(out)
            writer.writerow(["f0_hz","f1_hz","f2_hz","L_h","Ce_pf","Ck_pf","Cr_pf",
                             "coil_Q","S21_f0_dB","S21_2f0_dB","S21_3f0_dB","H2_rejection_relative_dB"])
            writer.writerows(rows)
    print("IDEAL_MODEL_CONSTRAINTS_AND_POWER_CONSERVATION_PASS")


if __name__ == "__main__":
    main()
