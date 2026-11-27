"""Simulation models for quadratic (QV) and square-root voting in token governance.

Four experiments, mapped to the open slides in the deck:

    1. wallet_splitting   (slide 7)  - a large holder splits tokens across wallets
    2. polarizer          (slide 8)  - negative votes as a way to block a disliked candidate
    3. faction            (slide 8)  - a coordinated faction pushes a candidate most dislike
    4. n_candidates       (slides 8, 9) - efficiency and attack cost vs number of options

All randomness goes through numpy Generators seeded explicitly, so results reproduce.
"""
import numpy as np
import pandas as pd


# =============================================================================
# Experiment 1: wallet splitting (Sybil attack) under square-root voting
# =============================================================================

def holder_distribution(n_small, whale_share, pareto_alpha, rng):
    """Token balances as fractions of total supply.

    One large holder ("whale") owns `whale_share` of supply. The other `n_small`
    holders split the rest according to a Pareto distribution, which gives the
    heavy-tailed concentration seen in real governance tokens (alpha = 1.16 is the
    classic 80/20 shape).
    """
    small = rng.pareto(pareto_alpha, n_small) + 1.0
    small *= (1.0 - whale_share) / small.sum()
    return whale_share, small


def whale_vote_share(whale, small, wallets, rule):
    """Whale's share of total voting power when it splits across `wallets` wallets.

    token: votes = tokens, so splitting changes nothing.
    sqrt:  votes = sqrt(tokens) per wallet. k equal wallets of whale/k tokens give
           k * sqrt(whale/k) = sqrt(k * whale) votes, i.e. sqrt(k) times more.
    """
    wallets = np.asarray(wallets, dtype=float)
    if rule == "token":
        return np.full_like(wallets, whale / (whale + small.sum()))
    if rule == "sqrt":
        w = np.sqrt(wallets * whale)
        return w / (w + np.sqrt(small).sum())
    raise ValueError(rule)


def breakeven_wallets(whale, small):
    """Wallets needed for the whale's sqrt share to equal its token-voting share.

    Solving sqrt(kW) / (sqrt(kW) + S) = W for k, with S = sum of sqrt(small balances),
    gives k* = W * S^2 / (1 - W)^2.
    """
    s = np.sqrt(small).sum()
    return whale * s**2 / (1.0 - whale) ** 2


def nakamoto_coefficient(power):
    """Smallest number of entities that together hold more than 50% of voting power."""
    p = np.sort(np.asarray(power))[::-1]
    return int(np.searchsorted(np.cumsum(p) / p.sum(), 0.5, side="right") + 1)


def experiment_wallet_splitting(wallets=(1, 2, 5, 10, 50, 100, 1000, 10000),
                                whale_share=0.30, n_small=999, pareto_alpha=1.16,
                                n_seeds=200, seed=0):
    """Whale vote share vs number of wallets, over many random holder populations.

    Returns (shares, breakeven), where `shares` has one row per (wallets, rule) with
    the median and 10th/90th percentile share, plus the median true Nakamoto
    coefficient (the whale counted as one entity, however many wallets it uses).
    """
    rng = np.random.default_rng(seed)
    wallets = np.asarray(wallets)
    rows, k_star = [], []
    store = {r: [] for r in ("token", "sqrt_honest", "sqrt_split")}
    naka = {r: [] for r in store}
    for _ in range(n_seeds):
        whale, small = holder_distribution(n_small, whale_share, pareto_alpha, rng)
        k_star.append(breakeven_wallets(whale, small))
        store["token"].append(whale_vote_share(whale, small, wallets, "token"))
        store["sqrt_honest"].append(whale_vote_share(whale, small, np.ones_like(wallets), "sqrt"))
        store["sqrt_split"].append(whale_vote_share(whale, small, wallets, "sqrt"))
        naka["token"].append([nakamoto_coefficient(np.r_[whale, small])] * len(wallets))
        naka["sqrt_honest"].append([nakamoto_coefficient(np.sqrt(np.r_[whale, small]))] * len(wallets))
        naka["sqrt_split"].append([nakamoto_coefficient(np.r_[np.sqrt(k * whale), np.sqrt(small)])
                                   for k in wallets])
    for rule, arr in store.items():
        arr = np.array(arr) * 100
        nk = np.median(np.array(naka[rule]), axis=0)
        for j, k in enumerate(wallets):
            rows.append(dict(wallets=int(k), rule=rule,
                             share_median=np.median(arr[:, j]),
                             share_p10=np.percentile(arr[:, j], 10),
                             share_p90=np.percentile(arr[:, j], 90),
                             nakamoto_median=nk[j]))
    k_star = np.array(k_star)
    breakeven = dict(median=float(np.median(k_star)),
                     p10=float(np.percentile(k_star, 10)),
                     p90=float(np.percentile(k_star, 90)))
    return pd.DataFrame(rows), breakeven


def breakeven_table(whale_shares=(0.05, 0.10, 0.30, 0.50), n_smalls=(100, 1000, 10000),
                    pareto_alpha=1.16, n_seeds=200, seed=1):
    """Median break-even wallet count across whale sizes and holder counts."""
    rng = np.random.default_rng(seed)
    rows = []
    for w in whale_shares:
        for n in n_smalls:
            ks = [breakeven_wallets(*holder_distribution(n, w, pareto_alpha, rng))
                  for _ in range(n_seeds)]
            rows.append(dict(whale_share_pct=round(100 * w), n_small_holders=n,
                             breakeven_wallets=np.median(ks)))
    return pd.DataFrame(rows).pivot(index="whale_share_pct", columns="n_small_holders",
                                    values="breakeven_wallets")


# =============================================================================
# Election model shared by experiments 2-4
# =============================================================================
#
# u[i, j] is voter i's utility if candidate (or proposal option) j wins.
# Welfare of j is sum_i u[i, j]; the utilitarian benchmark picks the max.
#
# Voting rules:
#   plurality    one person, one vote, for their favourite.
#   qv_positive  each voter has the same credit budget B and spends it with
#                sum(v^2) <= B, votes >= 0 only.
#   qv_signed    same budget, but votes can be negative (cost v^2 either way).
#
# "Sincere" QV voters spread votes in proportion to how much more (or less) they
# like each option than their average option: v_j proportional to u_j - mean(u).
# With equal pivot probabilities this is the budget-constrained optimum, because
# adding the same number of votes to every option costs credits and changes nothing.
# Positive-only voters keep the above-average part, max(u_j - mean(u), 0).

def draw_utilities(n_voters, n_cand, rng, n_blocs=4, quality_sd=0.3, bloc_sd=1.0,
                   taste_sd=1.0, bloc_intensity_sigma=0.75, voter_intensity_sigma=0.5):
    """Bloc-structured electorate: u_ij = intensity_i * (quality_j + bloc_taste_bj + taste_ij).

    Voters belong to one of `n_blocs` communities (e.g. LPs, builders, a VC's
    portfolio, a protocol's users), with random sizes. Members of a bloc share part
    of their preferences (bloc_taste), and some blocs care much more than others
    (bloc intensity), so intense minorities can exist.

    quality_j:   common component, how good option j is for everyone.
    bloc_taste:  shared preference of bloc b for option j.
    taste_ij:    individual preference.
    intensity_i: bloc intensity x individual intensity (both lognormal).

    With n_blocs=0 preferences are independent across voters. Every rule then picks
    the same option almost every time (the noise averages out), so comparing rules
    only means something when preferences are correlated.
    """
    u = rng.normal(0.0, quality_sd, n_cand) + rng.normal(0.0, taste_sd, (n_voters, n_cand))
    if n_blocs:
        bloc = rng.choice(n_blocs, n_voters, p=rng.dirichlet(np.full(n_blocs, 2.0)))
        u += rng.normal(0.0, bloc_sd, (n_blocs, n_cand))[bloc]
        s = rng.lognormal(0.0, bloc_intensity_sigma, n_blocs)[bloc]
    else:
        s = np.ones(n_voters)
    s = s * rng.lognormal(0.0, voter_intensity_sigma, n_voters)
    return s[:, None] * u


def token_balances(n_voters, rng, pareto_alpha=1.16):
    """Token holdings, drawn independently of preferences (Pareto, 80/20 shape)."""
    return rng.pareto(pareto_alpha, n_voters) + 1.0


def sincere_qv_votes(u, signed=True, budget=1.0):
    d = u - u.mean(axis=1, keepdims=True)
    if not signed:
        d = np.clip(d, 0.0, None)
    norm = np.linalg.norm(d, axis=1, keepdims=True)
    norm[norm == 0] = 1.0
    return np.sqrt(budget) * d / norm


def plurality_votes(u):
    v = np.zeros_like(u)
    v[np.arange(len(u)), u.argmax(axis=1)] = 1.0
    return v


RULES = {
    "plurality": plurality_votes,
    "qv_positive": lambda u: sincere_qv_votes(u, signed=False),
    "qv_signed": lambda u: sincere_qv_votes(u, signed=True),
}


def winner(votes):
    return int(votes.sum(axis=0).argmax())


def efficiency(u, w):
    """Normalized welfare: 100 = utilitarian best option, 0 = an average option."""
    W = u.sum(axis=0)
    span = W.max() - W.mean()
    return 100.0 * (W[w] - W.mean()) / span if span > 0 else 100.0


# =============================================================================
# Experiment 4: number of candidates (slide 9)
# =============================================================================

def token_rules(u, tokens):
    """The crypto versions: voting power comes from token holdings, not from a person.

    token_plurality: 1 token = 1 vote, all on the holder's favourite.
    sqrt_tokens:     square-root voting. Voting power sqrt(tokens), spread sincerely
                     with signed votes, i.e. QV with a credit budget equal to tokens.
    """
    return {"token_plurality": plurality_votes(u) * tokens[:, None],
            "sqrt_tokens": sincere_qv_votes(u, signed=True) * np.sqrt(tokens)[:, None]}


def experiment_n_candidates(ns=(2, 3, 5, 10, 20), n_voters=1001, n_trials=2000, seed=2,
                            **util_kw):
    """Efficiency of each rule as the number of options grows.

    Also returns, per rule, the attack cost: the number of extra coordinated voters
    (bribed voters or Sybil wallets, each with one person's budget) needed to make
    the honest winner lose, as a % of the electorate. An attacker backs the runner-up:
    with plurality or positive-only QV that moves the margin by 1 vote; with signed
    QV it splits +sqrt(1/2) on the runner-up and -sqrt(1/2) on the winner, moving the
    margin by sqrt(2).
    """
    rng = np.random.default_rng(seed)
    gain = {"plurality": 1.0, "qv_positive": 1.0, "qv_signed": np.sqrt(2.0)}
    names = [*RULES, "token_plurality", "sqrt_tokens"]
    rows = []
    for n in ns:
        eff = {r: [] for r in names}
        best = {r: [] for r in names}
        cost = {r: [] for r in RULES}
        for _ in range(n_trials):
            u = draw_utilities(n_voters, n, rng, **util_kw)
            opt = int(u.sum(axis=0).argmax())
            votes = {r: f(u) for r, f in RULES.items()}
            votes.update(token_rules(u, token_balances(n_voters, rng)))
            for r, v in votes.items():
                tally = v.sum(axis=0)
                w = int(tally.argmax())
                eff[r].append(efficiency(u, w))
                best[r].append(w == opt)
                if r in cost:
                    margin = tally[w] - np.delete(tally, w).max()
                    cost[r].append(100.0 * margin / gain[r] / n_voters)
        for r in names:
            e = np.array(eff[r])
            rows.append(dict(n_candidates=n, rule=r, efficiency=e.mean(),
                             efficiency_se=e.std(ddof=1) / np.sqrt(len(e)),
                             picks_best_pct=100 * np.mean(best[r]),
                             attack_cost_median_pct=np.median(cost[r]) if r in cost else np.nan))
    return pd.DataFrame(rows)


# =============================================================================
# Experiment 2: polarizing candidate (slide 8, upside of negative votes)
# =============================================================================

def polarizer_utilities(n_voters, n_moderates, bloc_share, rng, intensity_sigma=0.75):
    """Candidate 0 is loved by a bloc and disliked by everyone else.

    Bloc members: u(polarizer) ~ N(+2, 0.5).  Others: u(polarizer) ~ N(-2, 0.5).
    Everyone: u(moderate) ~ N(0.5, 1).  The polarizer's expected welfare per voter
    is 4b - 2, below the moderates' 0.5 whenever the bloc share b < 62.5%.
    """
    bloc = rng.random(n_voters) < bloc_share
    u = np.empty((n_voters, 1 + n_moderates))
    u[:, 0] = np.where(bloc, rng.normal(2.0, 0.5, n_voters), rng.normal(-2.0, 0.5, n_voters))
    u[:, 1:] = rng.normal(0.5, 1.0, (n_voters, n_moderates))
    return rng.lognormal(0.0, intensity_sigma, (n_voters, 1)) * u


def experiment_polarizer(bloc_shares=(0.20, 0.25, 0.30, 0.35, 0.40, 0.45, 0.50, 0.55, 0.60),
                         n_moderates=3, n_voters=1001, n_trials=1000, seed=3):
    rng = np.random.default_rng(seed)
    rows = []
    for b in bloc_shares:
        wins = {r: 0 for r in [*RULES, "utilitarian"]}
        for _ in range(n_trials):
            u = polarizer_utilities(n_voters, n_moderates, b, rng)
            for r, f in RULES.items():
                wins[r] += winner(f(u)) == 0
            wins["utilitarian"] += int(u.sum(axis=0).argmax()) == 0
        for r, c in wins.items():
            rows.append(dict(bloc_share=b, rule=r, polarizer_win_pct=100 * c / n_trials))
    return pd.DataFrame(rows)


# =============================================================================
# Experiment 3: coordinated faction (slide 8, risk of negative votes)
# =============================================================================

def experiment_faction(faction_shares=(0.02, 0.05, 0.08, 0.10, 0.15, 0.20, 0.25, 0.30, 0.40),
                       n_cand=5, n_voters=1001, n_trials=1000, seed=4, boost=1.0):
    """A faction pushes candidate A, an option most voters dislike.

    A's common quality is set to -0.5, so for non-faction voters it is unattractive.
    Faction members like A by `boost` more than their favourite other option.
    Everyone outside the faction votes sincerely. The faction knows from polling which
    rival is the frontrunner and votes strategically:

      plurality:    everyone in the faction votes A (same as sincere).
      qv_positive:  the whole budget on A, v_A = sqrt(B).
      qv_signed:    half the budget for A and half against the frontrunner F,
                    v_A = +sqrt(B/2), v_F = -sqrt(B/2). This maximizes v_A - v_F under
                    v_A^2 + v_F^2 <= B and moves the A-vs-F margin by sqrt(2B), which is
                    sqrt(2) times more than positive-only votes allow.
    Also records the sincere signed-QV result as a baseline.
    """
    rng = np.random.default_rng(seed)
    rows = []
    for f in faction_shares:
        wins = {"plurality": 0, "qv_positive": 0, "qv_signed": 0, "qv_signed_sincere": 0}
        welfare_loss = {k: [] for k in wins}
        n_fac = int(round(f * n_voters))
        for _ in range(n_trials):
            intensity = rng.lognormal(0.0, 0.75, (n_voters, 1))
            quality = rng.normal(0.0, 0.5, n_cand)
            quality[0] = -0.5
            taste = rng.normal(0.0, 1.0, (n_voters, n_cand))
            u = quality + taste
            u[:n_fac, 0] = u[:n_fac, 1:].max(axis=1) + boost
            u = intensity * u
            fac, rest = u[:n_fac], u[n_fac:]

            for rule in ("plurality", "qv_positive", "qv_signed"):
                v_rest = RULES[rule](rest)
                v_fac = np.zeros((n_fac, n_cand))
                if rule == "plurality":
                    v_fac[:, 0] = 1.0
                elif rule == "qv_positive":
                    v_fac[:, 0] = 1.0
                else:
                    front = 1 + int(v_rest[:, 1:].sum(axis=0).argmax())
                    v_fac[:, 0] = np.sqrt(0.5)
                    v_fac[:, front] = -np.sqrt(0.5)
                w = winner(np.vstack([v_fac, v_rest]))
                wins[rule] += w == 0
                welfare_loss[rule].append(100 - efficiency(u, w))
            w = winner(sincere_qv_votes(u, signed=True))
            wins["qv_signed_sincere"] += w == 0
            welfare_loss["qv_signed_sincere"].append(100 - efficiency(u, w))
        for rule, c in wins.items():
            rows.append(dict(faction_share=f, rule=rule, faction_win_pct=100 * c / n_trials,
                             mean_welfare_loss=np.mean(welfare_loss[rule])))
    return pd.DataFrame(rows)


def threshold(df, x, y, rule, level=50.0):
    """Smallest x at which `y` reaches `level`, interpolated linearly. None if never."""
    d = df[df.rule == rule].sort_values(x)
    xs, ys = d[x].to_numpy(), d[y].to_numpy()
    above = np.nonzero(ys >= level)[0]
    if len(above) == 0:
        return None
    i = above[0]
    if i == 0:
        return float(xs[0])
    return float(xs[i - 1] + (level - ys[i - 1]) * (xs[i] - xs[i - 1]) / (ys[i] - ys[i - 1]))
