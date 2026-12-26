# Choosing a forecast with a limited history

[Run the calculations](decision-reproduction.md) · [Earlier redraw study](redraw.md)

[Results for all six rules](decision-results.md) · [Paired uncertainty and transitions](decision-tables.md)

A sensor records 2,048 observations. Four forecasts already use the full record. Now imagine a separate rule that must choose one forecast without seeing any of the four outputs. Does giving **that rule** a longer record change what it chooses, and are the changes worth their cost?

Three examples separate the questions. Suppose the only alternatives are native and an edit. If the edit saves 0.002 on every draw, a rule can improve on native but can never beat always editing. With equally likely savings ±0.002 and informative older history, perfect selection saves 0.001 over either constant. A rule that gets the sign wrong every time loses 0.001 instead. Finally, a rule can improve by learning to stop making mistakes even when the most recent observations already determine the right action. This last improvement can occur with zero ideal value of the extra history.

## One draw, three displays

The four-action study uses its own synthetic sample. Each of 18,432 independent roots contains three related histories. It is separate from the [18,432 matched pairs](fresh-results.md) and from the exploratory [4,096 historical redraws](redraw.md). We set the design after seeing the exploratory work and fixed the methods before generating these new data. The analysis assumes independent roots conditional on the balanced allocation.

We use the [conditional Gaussian construction](redraw.md#why-the-redraw-has-the-required-law), with recent recurrence 0.6. Earlier observations come from law L (recurrence 0) or O (0.6). Write R for the last 512 rows, F for the last 1,024 and D for the complete 2,048. A root has the following structure.

| Display | Older law | Visible at 512 | At 1,024 | At 2,048 | Weight |
| --- | --- | --- | --- | --- | ---: |
| First | Assigned | R | A | Independent prefix given A and law | ¼ |
| Twin | Same | R | A | New prefix given A and law | ¼ |
| Third | Opposite | R | B | Prefix given B and opposite law | ½ |

A and B each extend R by 512 earlier rows. They use independent conditional draws. The third display balances the two older laws. It is excluded from twin comparisons. Equal root weights give the target mixture. Inference uses **one root** per observation. Each evaluation fold has 4,608 roots per assigned law, half on each device. Each root belongs to one fold and one device rank. Its 12 forecasts use the same group of 16 roots in separate calls for each display and action. Groups never cross folds.

## Four forecasts, one score

The protocol sends each full history through the same frozen Chronos-2 checkpoint four times. Each input and inverse transformation uses channel means and population standard deviations from R alone. In particular, different older observations cannot change the units. This common normalization differs from the natural normalization in the earlier matched comparison.

At a fixed target head let α denote self weight, c the weighted companion contribution and z the native output. The [four operations](controls.md) give N = z, G = z+c, C3 = (2−α)z and W = (z+c)/(2−α). W doubles companion odds and renormalizes. G and C3 have equal local total mass and G−C3 = (2−α)(W−N). Later hidden states can differ. The action sets, in tie order, are N/G, N/G/C3 and N/G/C3/W. Inference is shared across the three menus.

For lead j from 1 to 8, measured relative to the forecast origin, the conditional mean is 0.6 Y[j−8] + 0.4 X[j−8] + 0.4 Z[j−16]. Its variance is 0.68. These displayed parents agree across all three histories. Let q be a sorted, restored decile prediction, τ its level, and d = (q−μ)/σ. Expected single-pinball loss is σ[φ(d) + d(Φ(d)−τ)], using the standard normal density and distribution function. We average over eight leads and nine deciles.

Let dₐ be the loss of N minus the loss of a for one member. The bounded reward zₐ is dₐ clipped to ±b with b = 0.010. Native has reward zero. Larger rewards and lower losses are better. We clip after averaging the 72 losses, before combining members or comparing edits. Raw scores use the **same choices**. The raw oracle and fixed benchmark can have different winners. Simultaneous claims concern bounded rewards except where an explicit argument transfers a sign.

## How the rules learn

Each direction trains on 9,216 roots and predicts the other 9,216. Root assignments are fixed first. The training sample alone determines centering, population standard deviations (floor 10⁻⁸), parameters, splits and bins. No rule takes a true side, ordinal, fold, device, model output or realized loss as an input at prediction time. Exact ties take the earliest available action. The estimand averages performance of these two trained rules on new roots from this mixture. It does not describe a refit on all the data.

**Primary rule (paired ridge).** From R take the last 16 rows of all three channels and the means and standard deviations over the last 32, 128 and 512 rows. Standardize the 66 columns once across distinct training roots. With F available, use the preceding 512 rows to compare squared recurrence errors at 0 and 0.6, using lags 8 and 16 and both companion terms. Strictly lower error at 0.6 selects the recurrent class. The inferred class can be wrong.

Fit three reward regressions jointly within each inferred class, with an unpenalized intercept and ridge penalty 0.01 on the slopes in the mean squared objective. Supply two examples per training root, the twin average and the third reward. An empty class uses the pooled mean. With R only, average the two class predictions before taking the best action. With F, use the selected class prediction.

With D, split the oldest 1,024 rows into eight 128-row blocks. Within each block and channel take the mean, standard deviation and centered lag-eight product average. Standardize the 72 features across both members of the training twins in that inferred class. Regress their **reward differences on feature differences**, with no intercept, the same penalty and zero correction without twins. Add the fitted slope times the individual standardized prefix to the F scores, including for the third display. The extra rows enable a different rule. The two increments add 512 and 1,024 observations respectively. All menus mask these same predictions before maximizing.

**Alternatives.** A direct ridge and histogram boosting see the same 66, 67 or 139 features. Enriched boosting, extremely randomized trees and a policy tree also receive 20 summaries per visible 512-row block. These include means, scales, centered lag products at 1, 8 and 16, three contemporaneous cross-products and two lagged target–companion products. The resulting dimensions are 86, 107 and 219. Holding boosting fixed compares feature sets. Comparing the enriched procedures with the primary rule changes both the inputs and the fitting procedure.

Each alternative uses one, two or three distinct examples per root with weights 1, (½, ½) or (¼, ¼, ½). Collapse rewards on identical visible histories before fitting. Divide rewards by b. The ridge uses weighted standardization. Boosting fits each edit for 80 iterations with 15 leaves, learning rate 0.06 and no early stopping. The 96 randomized trees share three outputs. The depth-four policy tree maximizes weighted reward on training octile splits with at least 128 units of mass per child. See the [complete specifications](../experiments/history_choice/selector.py). The five alternatives were fixed before generation. All comparisons in the design reuse a single set of held-out decisions.

## Ideal gains and fitted gains

Write V(J) for the expected maximum conditional reward at visibility J. For member reward vectors x,y,z let u = (x+y)/2 and g = (u+z)/2. Use the same weights for the average of individual maxima O. Write Q, P and Dpay for the three rule payoffs at R, F and D. All maxima respect the menu under consideration.

* **Fitted gains** are T = P−Q, A = Dpay−P and Direct = Dpay−Q. Direct equals T+A on every root. Its uncertainty uses the paired endpoint difference, including the covariance between steps. Adding C3 or W can change both choices. For W the interaction is T₄−T₃ = (P₄−P₃)−(Q₄−Q₃).
* **Ideal first step.** Given R, the weighted mean g has the target expectation. Its observed maximum is optimistic by conditional Jensen. The F rule is feasible. Multiply P−max g by the indicator that the two class regressions disagree in action at R. The indicator depends only on R and the training fold. It discards part of a nonnegative conditional ideal increment. The resulting L is a lower witness for V(F)−V(R).
* **Ideal second step.** K = (max x + max y)/2 − max u compares the two twins. Given A and the side, the maximum of their mean is optimistic. Revealing the side can only improve an ideal F decision. Thus E K bounds V(D)−V(F) below. The feasible regret C = O−P bounds it above. The binary version uses the [stronger disagreement argument](redraw.md#from-a-switch-to-a-cost).
* **Ideal direct gain.** O−max g bounds V(D)−V(R) below in expectation. Feasible regret U = O−Q bounds it above. Hence U−K gives an upper witness for the first step. For two actions use the tighter binary residual in the subtraction. Nested information gives nonnegativity. The maximum possible regret of the best constant is b/2 in the binary case and at most b with more edits because N is available. The direct ideal gain equals the sum of ideal increments. Its interval uses its own witnesses.
* **Action exchange.** Compare full decisions on the twins with those same decisions interchanged. Average the two own-minus-exchanged rewards. The third member has no role here. A positive effect shows alignment with individual histories. This is neither a fitted history increment nor a comparison with an omniscient policy.

## Which uncertainty statements hold together?

The [offline calculation](../experiments/history_choice/limits.py) spends at most 0.05 across all the following one-sided errors. Separate earlier studies have their own error budgets. The plan gives raw counterparts, diagnostic components and descriptive summaries no separate simultaneous guarantee.

| Statements | Target | Error per statement |
| --- | --- | ---: |
| 1 | Binary conditional residual, with refinement | 0.0125 |
| 2–4 | Fitted first step for the three menus | 0.0025 |
| 5–7 | Ideal first step, lower | 0.0025 |
| 8–9 | Adding C3, then W at F | 0.0005 |
| 10 | Difference in first-step benefit when adding W | 0.0025 |
| 11–13 | Ideal first step, upper | 0.0005 |
| 14–15 | Four-action twin lower witness and fitted second step | 0.0025 |
| 16–17 | Ideal second step upper and twin action exchange lower | 0.0005 |
| 18–19 | Direct ideal lower and fitted direct lower | 0.0025 |
| 20 | Direct ideal upper | 0.0005 |
| 21–23 | Adaptation versus the best constant at R, F and D | 0.00125 |
| 24 | Four constant regrets and six trained regrets, both tails | 1/16,000 per tail |
| 25 | Learned comparisons, best-constant tests and history gains | 1/120,000 per tail |

For a signed contrast divide by its range scale, reversing sign for an upper bound. The normalized root scores h lie in [−1,1]. For each evaluation fold find the largest null mean m at which the following expression is at least the reciprocal of that fold's error allowance.

$$
\frac17\sum_{\lambda}\exp\left\{
\lambda\sum h+[\log(1-\lambda)+\lambda]\sum h^2-n\log(1+\lambda m)
\right\}.
$$

The grid is 0.025, 0.05, 0.10, 0.20, 0.40, 0.60 and 0.80. Taylor's integral remainder for log(1+λh) divided by h² is smallest at −1. Thus the exponential is bounded by the product of (1+λh)/(1+λm). Conditional independence across evaluation roots and the arithmetic–geometric mean inequality bound its expectation by one when the average mean is at most m. The mixture preserves this expectation bound. Markov's inequality yields the test. Restore units before averaging the two fold endpoints. Each training-dependent one-sided statement splits its error equally over the two directions. A union bound requires no independence between directions.

For nonnegative scores in [0,1] use the Bernoulli relative entropy endpoint with n times divergence equal to the log reciprocal tail probability. Convexity bounds the exponential moment by the chord through the endpoints. Multiplication and the arithmetic–geometric mean inequality allow unequal stratum means. The independent, unfitted witnesses in 1, 14 and 18 pool roots, with scales b/2, b and b. The [reduction code](../experiments/history_choice/moments.py) stores units with each paired moment.

### Best constant and full-information opportunity

For a fixed training direction the gain over always taking action a is a paired difference. Normalize by b against N or 2b against an edit. Average corresponding fold limits in original units, then take the minimum over actions. Pick any population-best constant in advance, allowing ties. If the minimum lower endpoint exceeds the true gain against this constant, its own endpoint must do so. This intersection–union argument needs no fourfold penalty. It does not certify four separate comparisons. The most successful constant in the sample need not be the best in the population.

The full-information oracle takes the best of these **four** forecasts per display. It need not predict as well as an optimal forecaster. Write Hₐ = O−gₐ for regret under constant a and M for the oracle reward minus the rule reward. The opportunity Ω is the smallest expected Hₐ. Adaptive gain is Ω−E M, including the cost of mistakes.

Group 24 bounds both tails of the four pooled H means (scale b for N, 2b otherwise) and the two M means for each primary window (scale 2b). Take minima of corresponding H endpoints and average corresponding M endpoints. For Ω in [a,b′] and E M in [c,d], a positive a gives capture in [1−d/a, 1−c/b′]. Zero opportunity makes the ratio undefined. An interval touching zero leaves the population percentage unresolved. Negative fractions indicate harm. No raw ratio has a protected interval.

At limited visibility, ideal residual regret lies in the direct or second-step ideal interval. At full visibility it is zero. Subtract that residual from both opportunity and regret, using opposite endpoints and a lower floor of zero. This gives the opportunity visible at that window and the remaining rule error. Bound the fraction of visible opportunity using all four endpoint ratios of signed adaptive gain to visible opportunity, capped above at one, only with a strictly positive lower denominator.

### Post hoc bound on full-history capture

For paired ridge at a given window, let θ be the average bounded reward of the two fitted rules under their respective held-out laws, less the reward of the best population constant. Since Ω uses that same benchmark, θ = Ω − E M. Capture is the ratio of population averages θ/Ω. Averaging percentages across folds or roots would change the target.

Write L for the direct lower limit on θ from statement 21, 22 or 23. On the same simultaneous event as group 24, if a > 0 then θ/Ω ≥ L/Ω. For L ≥ 0 this last ratio is smallest at the **largest** opportunity, giving q = L/b′. For L < 0 it is smallest at the **smallest** opportunity, giving q = L/a. Retain negative limits. Intersecting with the original interval gives **[max(1−d/a, q), 1−c/b′]**.

This implication uses the existing 95% guarantee. It spends no extra error probability and changes no test. Separate regret and opportunity limits can allow regret to exceed opportunity even when the paired gain rules that out. The [calculation](../experiments/history_choice/limits.py) rejects inconsistent bounds (including L + c > b′) and withholds the interval if a ≤ 0. It applies only to the full-history four-action opportunity. The same-visibility and raw comparisons stay as before.

### Alternative rules and history within each rule

Group 25 uses 60 tails for 15 paired primary-minus-alternative comparisons (two folds and two directions), 30 for the five alternatives versus the best constant at each window, and 30 for the three within-rule history changes of each alternative. For the best of five, minimize corresponding simultaneous endpoints across the alternatives. This step compares a primary rule with a competing set, which is a different question from comparison with a constant. Comparing enriched with matched boosting uses the difference of the two gaps with opposite endpoints. It yields no new independent test.

For the six-method history comparison the primary row reuses 4, 15 and 19. All changes are paired within the original evaluation roots. Uniform stepwise improvement requires all 12 adjacent lower limits to be strictly positive. Uniform net improvement requires all six direct lower limits to be strictly positive. A failure to establish either leaves that claim open. The 18 cells share observations, methods and windows. Neither their average nor the number of positive signs supplies another test.
