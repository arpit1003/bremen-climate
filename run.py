"""Run the queries and tests, print the results and draw the figure."""

import json
from pathlib import Path

import matplotlib

matplotlib.use("Agg")
import matplotlib.pyplot as plt

from analysis import database, holm, period_test, run, trend

HERE = Path(__file__).parent
NAMES = {"mean_temp": "Mean temperature (°C)", "summer_days": "Summer days (25 °C or more)",
         "hot_days": "Hot days (30 °C or more)", "frost_days": "Frost days (below 0 °C)",
         "rain_mm": "Rain (mm)"}
BLUE, RED, GREY = "#2c6e8f", "#c0392b", "#b9c2c6"


def main():
    con = database()
    yearly = run(con, "yearly").set_index("year")
    recent = yearly.loc[1950:]
    old, new = yearly.loc[1961:1990], yearly.loc[1996:2025]
    out = {"years": [int(recent.index[0]), int(recent.index[-1])], "indicators": {}}
    diffs = {c: period_test(old[c], new[c]) for c in NAMES}
    adjusted = holm([p for _, p in diffs.values()])
    for c, p in zip(NAMES, adjusted):
        b, lo, hi = trend(recent.index, recent[c])
        out["indicators"][c] = {
            "mean_1961_1990": round(float(old[c].mean()), 2),
            "mean_1996_2025": round(float(new[c].mean()), 2),
            "difference": round(diffs[c][0], 2), "p_holm": float(f"{p:.2g}"),
            "trend_per_decade": round(b, 2), "trend_95": [round(lo, 2), round(hi, 2)]}
    print(json.dumps(out, indent=2))
    for name in ("warmest_years", "longest_hot_spells"):
        table = run(con, name)
        out[name] = table.to_dict("records")
        print(table.to_string(index=False))
    (HERE / "results.json").write_text(json.dumps(out, indent=2) + "\n", encoding="utf-8")

    fig, axes = plt.subplots(1, 3, figsize=(13, 4), layout="constrained")
    for ax, c, colour in zip(axes, ("mean_temp", "hot_days", "frost_days"), (RED, RED, BLUE)):
        early = yearly.loc[:1949, c]
        ax.plot(early.index, early, ".", color=GREY, label="Before 1950 (station moved)")
        ax.plot(recent.index, recent[c], ".", color=colour, label="Since 1950")
        b = trend(recent.index, recent[c], n=10)[0]
        x = recent.index.to_numpy()
        ax.plot(x, recent[c].mean() + b / 10 * (x - x.mean()), color=colour, lw=2)
        ax.set_title(f"{NAMES[c]}: {b:+.1f} per decade")
        ax.spines[["top", "right"]].set_visible(False)
    axes[0].legend(frameon=False, loc="upper left")
    fig.savefig(HERE / "results.png", dpi=150)


if __name__ == "__main__":
    main()
