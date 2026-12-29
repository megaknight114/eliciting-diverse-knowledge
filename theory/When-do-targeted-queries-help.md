# When do targeted queries help a teacher reveal what it knows?

*Discussion note • December 2026 • New proof sketches for review, with no claim of priority*

A teacher can answer a question when asked and still almost never volunteer it. If we want a dataset with a specified mix of tasks, how many questions must we ask explicitly? How does the answer change when different tasks reveal the same information?

## The experiment

One passive draw returns a task $I$ from a known distribution $P$ and an answer from an unknown conditional law $K_I$. After $n$ independent draws, an algorithm may name up to $b$ tasks adaptively and receive fresh answers from the same conditional laws. Its goal is to simulate $m$ independent records from $QK$ for a known task distribution $Q$ absolutely continuous with respect to $P$. The error is the worst-case total variation distance between the law of the entire output batch and the target law. We count calls and allow arbitrary computation.

The original note allows any conditional laws on a countably infinite answer alphabet. It proposes that the minimax error then equals the least possible probability that the total count deficit exceeds $b$, over couplings of the passive and target multinomial counts. Its lower bound hides large random sets of valid answers. The model below removes the need for a large answer alphabet and allows reuse of answers.

## A concrete test with one unknown bit per task

Set $c=6/\pi^2$, $q_i=c/i^2$ and $p_i=c/\sigma(i)^2$. Let $\sigma(2j-1)=2^j$ and let $\sigma(2j)$ be the $j$th positive integer outside $\{2,4,8,\dots\}$. Both ranked frequency curves are identical. For $L_i=\log(q_i/p_i)$ and $T(t)=Q(L_i>t)$, the odd tasks have $L_{2j-1}=2j\log 2-2\log(2j-1)$ and the even tasks have $L_{2j}\le0$. Summing the odd tail gives $T(t)\sim C/t$ with $C=3\log(2)/\pi^2$.

**A benchmark with fresh answers.** For unrestricted conditional laws and $n=\lceil m^a\rceil$ with fixed $a>1$, the original note predicts a threshold of $[C/(a-1)] m/\log m$ targeted calls to leading order. Its proof counts missing records. Once answers are deterministic, one observation can cover many records, so the relevant count changes.

**Separate bits.** Task $i$ always returns the same unknown bit $f(i)$. Allow all binary functions. For this same pair $P,Q$, the order of targeted calls needed for vanishing error falls to $\Theta(\sqrt m)$ for any fixed polynomial passive budget.

*Lower bound.* For $n\le m^a$, take odd tasks $i=2j-1$ with $\sqrt m\le j\le2\sqrt m$. The probability that even one passive sample is in this band is at most $m^a c\sum_{j\ge\lceil\sqrt m\rceil}4^{-j}=o(1)$. The target batch contains order $\sqrt m$ distinct tasks in this band with high probability. Each has probability of order $1/m$, and distinct occupancy indicators have nonpositive covariances. Under a prior of independent fair task bits, the probability of guessing all these unseen bits correctly vanishes, even if the output tasks depend on the observed data. Test the event that the batch has at least a fixed small multiple of $\sqrt m$ distinct tasks in the band and all their answers agree with the true function. If the minimum required number is $r=\lfloor c_1\sqrt m\rfloor$ for sufficiently small $c_1>0$, at least $r-b$ different bits remain unobserved on the no-hit event. Conditional on the transcript and private randomness, the chance of guessing all of them is at most $2^{-(r-b)}$ when $b<r$. Averaging the event discrepancy over the prior gives minimax error tending to one for $b=o(\sqrt m)$.

*Upper bound.* Sample the desired task list first, query each distinct task once, and reuse the bit. Its expected number of distinct tasks is bounded by $\sum_i\min(1,mq_i)=O(\sqrt m)$, with variance at most the expectation. Thus $b=B\sqrt m$ for sufficiently large fixed $B$ suffices even with no passive draws.

**Shared bits.** Now impose $f(2j-1)=f(2j)$ for every $j$. Keep $P,Q$ unchanged. Each pair has target mass at most five times its passive mass because $\sigma(2j)\le 2j$. Rejection sample pairs at envelope five, then redraw the task within each pair using its conditional law under $Q$. The observed bit remains correct. With $n=10m$ and $b=0$, the error tends to zero.

## A possible collaboration

**Open question for this project.** Suppose task $i$ returns an independent Bernoulli draw of unknown mean $\theta_i\in[1/4,3/4]$ on each call. For $n=\lceil m^a\rceil$, $a>1$, does the unrestricted leading constant $C/(a-1)$ still apply at fixed total variation tolerance? A finite alphabet rules out the original hidden-set proof.

**First check.** Consider a tail $A=\{L>(a-1+\eta)\log m\}$ with $\eta>0$. Its target count has mean $k=mQ(A)\sim Cm/((a-1+\eta)\log m)$, but its passive count has mean at most $m^{-\eta}k(1+o(1))$. Give all tasks in $A$ a common unknown mean and fix the rest. Estimation or testing of this one mean should rule out $b=o(k)$. The sharper challenge is to force total variation close to one for every fixed fractional shortfall in $b$. Could several disjoint blocks with independent means do this even against adaptive allocations? A counterexample or a precise limitation would be valuable too.

This is a question about simulating datasets. It does not establish a scaling law for pretraining loss, reasoning depth or the quality of generated answers. The infinite task family matters. For a fixed finite set with bounded density ratio, ordinary rejection sampling already gives a linear upper bound.

Related starting points include [Block and Polyanskiy on approximate rejection sampling](https://proceedings.mlr.press/v195/block23a.html), [Axelrod et al. on sample amplification](https://arxiv.org/abs/2201.04315) [Thams et al. on testing under shifts](https://arxiv.org/abs/2105.10821) and [Gnedin et al. on classical occupancy asymptotics](https://arxiv.org/abs/math/0701718).
