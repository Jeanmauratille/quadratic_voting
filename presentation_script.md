# Presentation Script

Sample talking points for each slide of `final_project_outline.pptx`. Aim for about 1.5 to 2 minutes per slide (roughly 15 to 20 minutes total). Items in **[brackets]** need your own results or a decision before presenting.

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
- Walk the table: 1 vote costs 1, 2 votes cost 4, 3 votes cost 9. The next vote always costs more (2v+1), so each extra vote gets pricier.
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

## Slide 7: Gaming and Perverse Incentives

- Even a good rule can be gamed: strategic voters can misreport intensity, and large holders can split across wallets to evade the penalty.
- There is also an incentive to bribe many cheap voters.
- Explain the simulation: we compare a large holder's share of the vote under token-weighted voting, honest QV, and QV when the holder splits across wallets.
- **[Replace with your simulation result.]** The current chart is placeholder data.
- Point to make: **[state what the simulation shows, e.g. how quickly splitting erases QV's dampening effect]**.

## Slide 8: Negative Votes

- Idea: let voters spend credits **against** a proposal. The cost stays v² and the sign is free.
- Upside: voters can signal how strongly they object, and a passionate minority is protected.
- Risks: strategic negative voting and retaliation, and cheap sabotage of rivals' proposals.
- **[Add your finding: does the equilibrium change? How do negative votes affect large-holder and Sybil results?]**
- Our sources don't cover negative votes, so say clearly which parts are our own analysis.

## Slide 9: Effect of the Number of Candidates

- With 2 options, QV is close to majority rule, so there is little to allocate.
- More options give more room to express intensity, but the budget is spread thinner and strategy gets harder.
- The open question: does QV's advantage grow with the number of candidates?
- **[Replace with your simulation result.]** The current chart is placeholder data.
- Point to make: **[state what the simulation shows about welfare gain as candidates increase]**.

## Slide 10: Conclusions and Remaining Questions

- Conclusion 1: QV and square-root voting move governance toward fairness. Intensity of preference counts and power is less concentrated in majority tokenholders.
- Conclusion 2: fairness has a cost. Identity checks can conflict with crypto's ethos, and collusion needs anti-collusion tools.
- **[Key finding from the simulations.]**
- Open questions:
  - Can Sybil resistance be achieved without sacrificing privacy?
  - How far can fairness go while staying decentralized?
  - **[What our results say about negative votes and the number of candidates.]**
- Close by returning to the title question: a fairer vote is achievable, but not for free.
- Invite questions.

---

## Sources to cite

- Jump Crypto, "Square Root Voting": <https://jumpcrypto.com/resources/square-root-voting>
- Vitalik Buterin, "Moving beyond coin voting governance": <https://vitalik.eth.limo/general/2021/08/16/voting3.html>
