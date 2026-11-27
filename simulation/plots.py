"""Figures for the simulation, styled to match the deck (dark background, lime/coral/violet).

Every series also gets its own marker and line style plus a direct label, so the
charts stay readable for colour-blind viewers and in greyscale print.
"""
import matplotlib.pyplot as plt
import numpy as np

BG, PANEL, INK, MUTED, GRID = "#17171C", "#26262E", "#F4F4F6", "#9A9AA8", "#3A3A44"
LIME, CORAL, VIOLET, SKY = "#C6F432", "#FF6B5B", "#9B8CFF", "#5BC8FF"

# Fixed colour per entity, the same in every figure.
STYLE = {
    "plurality":         dict(color=MUTED,  marker="s", ls="-",  label="1 person, 1 vote"),
    "token_plurality":   dict(color=SKY,    marker="D", ls="-.", label="1 token, 1 vote"),
    "qv_positive":       dict(color=VIOLET, marker="^", ls="-",  label="QV, positive votes only"),
    "qv_signed":         dict(color=LIME,   marker="o", ls="-",  label="QV, positive + negative"),
    "sqrt_tokens":       dict(color=CORAL,  marker="v", ls="--", label="Square-root token voting"),
    "utilitarian":       dict(color=INK,    marker="",  ls=":",  label="Utilitarian benchmark"),
    "qv_signed_sincere": dict(color=LIME,   marker="o", ls=":",  label="QV ±, faction votes sincerely"),
    "token":             dict(color=MUTED,  marker="s", ls="-",  label="1 token, 1 vote"),
    "sqrt_honest":       dict(color=LIME,   marker="o", ls="-",  label="√tokens, one wallet"),
    "sqrt_split":        dict(color=CORAL,  marker="^", ls="-",  label="√tokens, whale splits wallets"),
}


def _axes(title, xlabel, ylabel):
    fig, ax = plt.subplots(figsize=(9, 5.4), dpi=150)
    fig.patch.set_facecolor(BG)
    ax.set_facecolor(BG)
    ax.set_title(title, color=INK, fontsize=14, fontweight="bold", loc="left", pad=14)
    ax.set_xlabel(xlabel, color=MUTED, fontsize=11)
    ax.set_ylabel(ylabel, color=MUTED, fontsize=11)
    ax.tick_params(colors=MUTED, labelsize=10, length=0)
    for s in ax.spines.values():
        s.set_visible(False)
    ax.grid(axis="y", color=GRID, lw=0.8)
    ax.set_axisbelow(True)
    return fig, ax


def _line(ax, x, y, key, label_end=True, dy=0):
    st = STYLE[key]
    ax.plot(x, y, color=st["color"], ls=st["ls"], lw=2, marker=st["marker"] or None,
            ms=7, markeredgecolor=BG, markeredgewidth=1.5, label=st["label"])
    if label_end:
        ax.annotate(st["label"], (x[-1], y[-1]), xytext=(8, dy), textcoords="offset points",
                    color=INK, fontsize=9, va="center")


def _legend(ax):
    leg = ax.legend(loc="upper center", bbox_to_anchor=(0.5, -0.14), ncol=3, frameon=False,
                    fontsize=9, labelcolor=INK)
    return leg


def _finish(fig, path, note=None):
    if note:
        fig.text(0.01, 0.005, note, color=MUTED, fontsize=8, ha="left", va="bottom")
    fig.tight_layout()
    if path:
        fig.savefig(path, facecolor=BG, bbox_inches="tight")
    return fig


def fig_wallets(df, breakeven, path=None):
    fig, ax = _axes("Large holder's share of voting power vs wallets used",
                    "Number of wallets the large holder splits into (log scale)",
                    "Share of total votes (%)")
    for key, dy in (("token", -8), ("sqrt_honest", 0), ("sqrt_split", 0)):
        d = df[df.rule == key].sort_values("wallets")
        x, y = d.wallets.to_numpy(), d.share_median.to_numpy()
        if key == "sqrt_split":
            ax.fill_between(x, d.share_p10, d.share_p90, color=CORAL, alpha=0.15, lw=0)
        _line(ax, x, y, key, label_end=False)
    ax.set_xscale("log")
    ticks = sorted(df.wallets.unique())
    ax.set_xticks(ticks, [f"{t:,}" for t in ticks])
    ax.minorticks_off()
    k = breakeven["median"]
    ax.axvline(k, color=INK, lw=1, ls=":")
    ax.annotate(f"break-even ≈ {k:,.0f} wallets:\nsplitting fully undoes √ voting",
                (k, 8), xytext=(10, 0), textcoords="offset points", color=INK, fontsize=9)
    ax.set_ylim(0, 100)
    _legend(ax)
    return _finish(fig, path, "Whale holds 30% of supply; 999 other holders, Pareto(1.16). "
                              "Median of 200 random populations, band = 10th–90th percentile.")


def fig_polarizer(df, path=None):
    fig, ax = _axes("How often a polarizing candidate wins",
                    "Share of voters in the polarizer's bloc (%)", "Polarizer win rate (%)")
    for key, dy in (("plurality", 0), ("qv_positive", 0), ("qv_signed", 0), ("utilitarian", 0)):
        d = df[df.rule == key].sort_values("bloc_share")
        _line(ax, 100 * d.bloc_share.to_numpy(), d.polarizer_win_pct.to_numpy(), key, label_end=False)
    ax.set_ylim(-3, 103)
    _legend(ax)
    return _finish(fig, path, "1 polarizer + 3 moderates, 1,001 voters, 1,000 trials per point. "
                              "The polarizer is the welfare-worse choice whenever its bloc is below 62.5%.")


def fig_faction(df, path=None):
    fig, ax = _axes("A coordinated faction pushing a candidate most voters dislike",
                    "Faction size (% of voters)", "Faction's candidate wins (%)")
    for key in ("plurality", "qv_positive", "qv_signed", "qv_signed_sincere"):
        d = df[df.rule == key].sort_values("faction_share")
        _line(ax, 100 * d.faction_share.to_numpy(), d.faction_win_pct.to_numpy(), key, label_end=False)
    ax.set_ylim(-3, 103)
    _legend(ax)
    return _finish(fig, path, "5 candidates, 1,001 voters, 1,000 trials per point. Faction votes "
                              "strategically (QV ±: half for its candidate, half against the frontrunner).")


def fig_efficiency(df, path=None):
    fig, ax = _axes("Welfare of the winning option vs number of options",
                    "Number of candidates / options", "Efficiency (100 = utilitarian best)")
    order = ("qv_signed", "sqrt_tokens", "qv_positive", "plurality", "token_plurality")
    for key in order:
        d = df[df.rule == key].sort_values("n_candidates")
        _line(ax, d.n_candidates.to_numpy(), d.efficiency.to_numpy(), key, label_end=False)
    ax.set_xscale("log")
    ns = sorted(df.n_candidates.unique())
    ax.set_xticks(ns, [str(n) for n in ns])
    ax.minorticks_off()
    _legend(ax)
    return _finish(fig, path, "1,001 voters in 4 blocs of random size; 2,000 trials per point. "
                              "Efficiency: 100 = best option, 0 = average option.")


def fig_attack_cost(df, path=None):
    fig, ax = _axes("Coordinated voters needed to overturn the honest result",
                    "Number of candidates / options", "Attackers needed (% of electorate, median)")
    for key in ("plurality", "qv_positive", "qv_signed"):
        d = df[df.rule == key].sort_values("n_candidates")
        _line(ax, d.n_candidates.to_numpy(), d.attack_cost_median_pct.to_numpy(), key, label_end=False)
    ax.set_xscale("log")
    ns = sorted(df.n_candidates.unique())
    ax.set_xticks(ns, [str(n) for n in ns])
    ax.minorticks_off()
    ax.set_ylim(bottom=0)
    _legend(ax)
    return _finish(fig, path, "Each attacker (bribed voter or Sybil wallet) has one voter's budget "
                              "and backs the runner-up; with negative votes it also votes against the winner.")
