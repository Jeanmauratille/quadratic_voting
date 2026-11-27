# Simulation

Monte Carlo experiments behind slides 7–10.

## Files

| File | What it is |
|---|---|
| `qv_sim.py` | The models: voters, voting rules, and the four experiments |
| `plots.py` | Charts in the deck's colours |
| `run_all.py` | Runs everything and writes `results/` and `figures/` (about 15 s) |
| `qv_simulation.ipynb` | Walkthrough: what each experiment does, the charts, the takeaways |
| `results/summary.json` | Slide-ready numbers: chart series for slides 7 and 9, key figures for slide 8 |

Run `python3 run_all.py` from this folder. Everything is seeded, so results reproduce exactly.

## Experiments

1. **Wallet splitting (slide 7).** A holder with 30% of supply splits into *k* wallets under √tokens voting. *k* wallets give √k times the votes.
2. **Polarizing candidate (slide 8).** Can negative votes block an option that a bloc loves and everyone else dislikes?
3. **Coordinated faction (slide 8).** A faction pushes a disliked option, voting half for it and half against the frontrunner.
4. **Number of options (slides 8–9).** Efficiency (welfare of the winner) and attack cost (coordinated voters needed to flip the result), for 2 to 20 options.

## Headline results

| Question | Result |
|---|---|
| Wallet splitting | √ voting cuts a 30% holder to ~2.6% of votes, but ~257 wallets (10th–90th pct: 170–295) restore its full 30%. With 10,000 wallets it reaches ~73%, *more* than under token voting. |
| Negative votes: upside | A polarizer wins with a ~33% bloc under 1p1v, ~42% under positive-only QV, and needs ~57% with negative votes. |
| Negative votes: risk | Each strategic voter gets √2 times the leverage on a pairwise margin. Against a disliked option the majority's downvotes still win: a faction needs ~30% to win half the time (vs ~23% under 1p1v). |
| Number of options | At 2 options, equal-budget QV = majority rule (gain 0). The gain grows to ~+11 efficiency points at 20 options. 1 token, 1 vote is ~15–25 points worse than everything else. |
| Attack cost vs options | Attackers needed to flip the result fall from ~27% (2 options) to ~2.5% (20 options, QV ±) vs ~5% (1p1v). |

## Main assumptions

- Voters are sincere and treat all options as equally likely to be pivotal, except where a strategic faction or attacker is modelled explicitly.
- Preferences are synthetic: 4 voter blocs of random size, with lognormal intensity. With independent voters, every rule picks the same option ~99% of the time.
- Token holdings are Pareto (80/20) and independent of preferences.
- Attack cost counts voters, each with one voter's budget, not money.
