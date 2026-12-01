# Presentation Script

Sample talking points for each slide of `final_project_outline.pptx`. Aim for about 1.5 to 2 minutes per slide (roughly 15 to 20 minutes total). Numbers on slides 7 to 10 come from our simulation (`simulation/results/summary.json`).

---

## Slide 1: Title

- Introduce the team: Phoebe Fingold, Alex Gatti Roaf, Jean Mauratille.
- Our question: can we design a **fair** voting mechanism for crypto governance without giving up crypto's **ethos**?
- Define the two halves of the graphic:
  - Fair = efficient and equitable.
  - Ethos = decentralized, inclusive and secure.
- Preview: we look at quadratic voting (QV) and square-root voting, what they fix, and where they fall short.

## Slide 2: The Problem: What is a Fair Vote?

- Governance has two goals: be **efficient** (maximize total expected value for constituents) and **equitable** (treat everyone equally).
- Problem 1: one-person-one-vote treats every voter the same, so it ignores **intensity of preference**.
- Problem 2: one-token-one-vote lets a few large holders dominate. A majority can even expropriate the minority (a governance attack).
- Voting rights can also be bought: unbundled through wrapper contracts, lending platforms or exchanges.
- Our goal is to balance efficiency and equity in a way that fits crypto's ethos of inclusive, decentralized governance.

## Slide 3: Quadratic Voting: Mechanics and a Worked Example

- The rule: you can vote as many times as you like, but you pay the **square** of your votes (cost = v²).
- Walk the table: 1 vote costs 1, 2 votes cost 4, 3 votes cost 9.
- Explain the "Next vote costs" column: it is the **extra** credits you pay to go from your current number of votes to one more.
  - Read each row as "if I already hold v votes, what does vote number v+1 cost?"
  - Example: you hold 1 vote (total cost 1). Moving to 2 votes brings the total to 4, so the next vote costs 4 − 1 = **3** credits.
  - Example: you hold 3 votes (total cost 9). Moving to 4 votes brings the total to 16, so the next vote costs 16 − 9 = **7** credits.
  - The formula is 2v+1, so the price of each additional vote rises by 2 every time (3, 5, 7, 9...).
  - Why it matters: the first votes are cheap and later ones are expensive, so you only keep buying votes on an issue while you care about it more than the rising price. That is how spending ends up tracking intensity.
- Two ways to run it:
  - Multi-issue ballot: a credit budget spread across many options. Hard to use.
  - Single-issue ballot: voters pay to vote and proceeds go back to the community. Unpopular because it requires explicit payment.
- Worked example: with 10 credits, if you care 3x as much about issue A as B, the best split is 3 votes on A (9 credits) and 1 vote on B (1 credit).
- Takeaway: spending is proportional to how much you care, so intensity gets a voice.

## Slide 4: Square-Root Voting and its Connection to QV

- Square-root voting: votes grow with the **square root** of tokens. This is the same curve as QV's cost, read in reverse.
- Twice as passionate means twice the influence, but it costs 4x as many votes.
- It checks majority power by raising the **Nakamoto coefficient**: the minimum number of independent holders who could together control a majority. Higher means more decentralized.
- It also dissuades large buyers from harvesting votes from sellers.
- The link: square-root voting is a specific variant of QV that is easier to explain and needs no explicit payment.
- More generally, any power function with an exponent in (0,1) works. Near 1 is more efficient and near 0 is more equitable.

## Slide 5: Do they Work? Problems Addressed

- **Balances efficiency and equity:** influence still rises with commitment, but at a diminishing rate. The mechanism is partially efficient and partially equitable.
- **Inclusive by design:** protects minority tokenholders while still letting holders signal how strongly they care.
- **Harder to capture:** higher Nakamoto coefficient, and less vote harvesting. The caveat is that this only holds if holders can't split into many wallets.
- Bottom line: fairer, more inclusive governance that fits crypto's ethos, as long as Sybil attacks are contained.
- Transition: "That caveat is where things get hard."

## Slide 6: Do they Work? Limits

- **Identity splitting (Sybil attack):** splitting tokens across wallets defeats the penalty.
  - Every fix has a cost: identity checks erode privacy, friction fades as gas costs fall, challenge systems need arbitration, and minimum staking excludes small holders.
- **Unbundling and collusion:** the same wrapper, lending and exchange tricks could sell voting power under QV too, unless anti-collusion tools are in place.
- **No individual accountability:** neither mechanism makes voters individually accountable for outcomes.
- **Wealth still buys influence:** just at a diminished rate.
- Tension to highlight: the fix for Sybil attacks (proof of personhood) can conflict with crypto's ethos.

## Slide 7: Gaming: Wallet Splitting Undoes √ Voting

- Even a good rule can be gamed: strategic voters can misreport intensity, large holders can split across wallets, and there is an incentive to bribe many cheap voters.
- The math of splitting: T tokens in k wallets give k · √(T/k) = √k · √T votes, so k wallets multiply your votes by √k. Wallets are free to create.
- Explain the simulation: one holder owns 30% of all tokens, and 999 others share the rest with an 80/20 (Pareto) distribution. We track the holder's share of the vote as it splits.
- Walk the chart:
  - Grey: token voting. The holder has 30% no matter what.
  - Green: honest √ voting. The holder drops to **2.6%** of votes, and the Nakamoto coefficient rises from **9** to about **285**.
  - Red: the holder splits. About **257 wallets** (170 to 295 across random populations) restore its full 30%. At **10,000 wallets** it has **73%**, and the Nakamoto coefficient falls to **1**.
- Point to make: without Sybil resistance, √ voting can be **worse** than token voting, because honest holders still pay the penalty and the cheater doesn't.

## Slide 8: Negative Votes: Better Blocking, More Leverage

- Idea: let voters spend credits **against** an option. The cost stays v² and the sign is free.
- Explain the chart: it shows the share of voters a group needs to win half the time. Higher means it is harder to impose an option most people dislike.
- Upside (left bars): a divisive option, loved by a bloc and disliked by everyone else.
  - Under 1p1v its bloc wins with about **33%**, because the majority splits its votes across the alternatives and can't vote against it.
  - Positive-only QV raises that to about **42%**. With negative votes it needs about **57%**, close to the ideal of 62.5%.
- Risks (right bars): a faction pushing an option most voters dislike.
  - Under QV with negative votes, the faction can vote for its option **and** against the frontrunner. That moves the margin by **√2** times as much per voter, and cuts the faction's requirement from about **39%** (sincere) to about **30%** (strategic).
  - On balance the majority's negative votes still win: 30% is more than the 23% a faction needs under 1p1v.
  - Results are cheaper to flip with many options: about **2.5%** of voters at 20 options, against 5.2% under 1p1v.
  - Cheap sabotage: in our data, a 15% faction voting against the frontrunner rarely wins, but it lowers the quality of the winner more than under 1p1v (about 18 vs 7 efficiency points lost). This is **our own reading** of the results.
- Our readings don't cover negative votes beyond Lalley & Weyl's model, so say clearly that these numbers come from our simulation.

## Slide 9: Effect of the Number of Candidates

- Explain efficiency: 100 means the rule picked the best option for the group, and 0 means it did no better than an average option.
- Left chart:
  - With **2 options**, QV is identical to majority rule. Everyone spends their whole budget on their side, so all ballots weigh the same. Many DAO votes are yes/no.
  - QV's advantage **grows** with the number of options: from +3 points at 3 options to **+11** at 20. Ordinary voting suffers from vote splitting, and QV lets voters express intensity across a full ranking.
  - Square-root token voting tracks QV almost exactly, as long as nobody splits wallets.
  - 1 token, 1 vote is the worst rule throughout, **12 to 17 points** behind 1p1v.
- Right chart: the share of coordinated voters (bribed voters or fake wallets) needed to flip the result.
  - It falls from about **27%** with 2 options to **5%** (1p1v) and **2.5%** (QV with negative votes) at 20 options, because the winning margin shrinks.
- Point to make: the rule that picks best with many options is also the cheapest to attack.

## Slide 10: Conclusions and Remaining Questions

- Conclusion 1: QV and √ voting make intensity count and dilute large holders. A 30% holder drops to 2.6% of votes, and QV picks better winners as the number of options grows.
- Conclusion 2: but only with one identity per voter. About 257 wallets undo √ voting, and 10,000 give a single holder 73%.
- Conclusion 3: negative votes help a majority block divisive options, but give attackers √2 leverage.
- Open questions:
  - Can Sybil resistance be achieved without sacrificing privacy?
  - How far can fairness go while staying decentralized?
  - Can we keep QV's gains with many options while making results harder to flip (for example, MACI against bribery)?
- Caveats if asked: preferences are synthetic (4 voter blocs), voters are sincere unless modelled as attackers, token holdings are independent of preferences, and attack cost counts voters, not dollars.
- Close by returning to the title question: a fairer vote is achievable, but not for free.
- Invite questions.

---

## Sources to cite

- Jump Crypto, "Square Root Voting": <https://jumpcrypto.com/resources/square-root-voting>
- Vitalik Buterin, "Moving beyond coin voting governance": <https://vitalik.eth.limo/general/2021/08/16/voting3.html>
- Lalley & Weyl, "Quadratic Voting: How Mechanism Design Can Radicalize Democracy" (2018)
- Our simulation: `simulation/` (run `python3 run_all.py`; numbers in `simulation/results/summary.json`)
