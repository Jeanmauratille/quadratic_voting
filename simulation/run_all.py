"""Run every experiment and save the results.

Run from this folder:  python3 run_all.py      (about 30 seconds)

Writes:
    results/*.csv        full tables for each experiment
    results/summary.json slide-ready numbers (chart series for slides 7 and 9, key figures for 8)
    figures/*.png        charts in the deck's colours
"""
import json
import os

import matplotlib
matplotlib.use("Agg")

import plots
import qv_sim as q

HERE = os.path.dirname(os.path.abspath(__file__))
RES, FIG = os.path.join(HERE, "results"), os.path.join(HERE, "figures")
os.makedirs(RES, exist_ok=True)
os.makedirs(FIG, exist_ok=True)


def r1(x):
    return None if x is None else round(float(x), 1)


def main():
    print("1/4 wallet splitting ...")
    wallets, breakeven = q.experiment_wallet_splitting()
    be_table = q.breakeven_table()
    wallets.to_csv(os.path.join(RES, "wallet_splitting.csv"), index=False)
    be_table.to_csv(os.path.join(RES, "breakeven_wallets.csv"))
    plots.fig_wallets(wallets, breakeven, os.path.join(FIG, "slide7_wallet_splitting.png"))

    print("2/4 polarizing candidate ...")
    polar = q.experiment_polarizer()
    polar.to_csv(os.path.join(RES, "polarizer.csv"), index=False)
    plots.fig_polarizer(polar, os.path.join(FIG, "slide8_polarizer.png"))

    print("3/4 coordinated faction ...")
    faction = q.experiment_faction()
    faction.to_csv(os.path.join(RES, "faction.csv"), index=False)
    plots.fig_faction(faction, os.path.join(FIG, "slide8_faction.png"))

    print("4/4 number of candidates ...")
    cands = q.experiment_n_candidates()
    cands.to_csv(os.path.join(RES, "n_candidates.csv"), index=False)
    plots.fig_efficiency(cands, os.path.join(FIG, "slide9_efficiency.png"))
    plots.fig_attack_cost(cands, os.path.join(FIG, "slide8_9_attack_cost.png"))

    # ---- slide-ready summary -------------------------------------------------
    w = wallets.pivot(index="wallets", columns="rule", values="share_median")
    e = cands.pivot(index="n_candidates", columns="rule", values="efficiency")
    a = cands.pivot(index="n_candidates", columns="rule", values="attack_cost_median_pct")
    summary = {
        "slide7_wallet_splitting": {
            "categories": [str(k) for k in w.index],
            "series": {
                "Token-weighted": [r1(v) for v in w["token"]],
                "√tokens, one wallet": [r1(v) for v in w["sqrt_honest"]],
                "√tokens, large holder splits wallets": [r1(v) for v in w["sqrt_split"]],
            },
            "breakeven_wallets_median": round(breakeven["median"]),
            "breakeven_wallets_p10_p90": [round(breakeven["p10"]), round(breakeven["p90"])],
            "nakamoto_true": {str(k): float(v) for k, v in wallets[wallets.rule == "sqrt_split"]
                              .set_index("wallets").nakamoto_median.items()},
            "nakamoto_token_voting": float(wallets[wallets.rule == "token"].nakamoto_median.iloc[0]),
        },
        "slide8_negative_votes": {
            "polarizer_bloc_share_to_win_50pct": {
                r: r1(100 * x) if (x := q.threshold(polar, "bloc_share", "polarizer_win_pct", r)) else None
                for r in ("plurality", "qv_positive", "qv_signed", "utilitarian")},
            "faction_share_to_win_50pct": {
                r: r1(100 * x) if (x := q.threshold(faction, "faction_share", "faction_win_pct", r)) else None
                for r in ("plurality", "qv_positive", "qv_signed", "qv_signed_sincere")},
            "attack_cost_pct_by_n": {r: {str(n): r1(v) for n, v in a[r].items()}
                                     for r in ("plurality", "qv_positive", "qv_signed")},
        },
        "slide9_n_candidates": {
            "categories": [str(n) for n in e.index],
            "efficiency": {r: [r1(v) for v in e[r]] for r in e.columns},
            "series": {
                "QV ± gain vs 1p1v (pts)": [r1(v) for v in e["qv_signed"] - e["plurality"]],
                "QV + gain vs 1p1v (pts)": [r1(v) for v in e["qv_positive"] - e["plurality"]],
            },
        },
    }
    with open(os.path.join(RES, "summary.json"), "w") as f:
        json.dump(summary, f, indent=2, ensure_ascii=False)
    print(json.dumps(summary, indent=2, ensure_ascii=False))
    print("\nBreak-even wallets by whale share (rows) and number of other holders (columns):")
    print(be_table.round(0).to_string())


if __name__ == "__main__":
    main()
