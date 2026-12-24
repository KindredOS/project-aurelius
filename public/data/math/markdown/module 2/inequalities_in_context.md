## Beyond Exact Equality

[Prompt Wrap Start]
In everyday life, exact targets are rare—speed limits, bridge weight ratings, and minimum battery reserves all define safe zones rather than single numbers. Prompt: Where in your daily routine do you follow a "no more than" or "at least" rule instead of an exact equality?
[Prompt Wrap End]

An equation says two expressions are *exactly* equal (`x = 10`). An **inequality** compares two expressions that do not have to be equal, describing a whole range of acceptable values instead of a single solution.

If an elevator holds at most `1,200` kg, `1,199` kg is safe, `850` kg is safe, and `1,200` kg is safe—only weights above `1,200` kg fail. Inequalities let us model limits, budgets, safety margins, and minimum thresholds with precision.

[interactive element]

---

## The Four Inequality Symbols

[Prompt Wrap Start]
English phrases like "at least," "under," and "no more than" each carry subtle boundary rules. Prompt: What is the difference between saying a bridge height clearance is "less than 4 meters" versus "at most 4 meters"?
[Prompt Wrap End]

Four symbols capture every inequality comparison:
- `<` (**less than**): strictly smaller (`x < 10` excludes `10`).
- `>` (**greater than**): strictly larger (`x > 10` excludes `10`).
- `≤` (**less than or equal to**): at most (`x ≤ 10` includes `10`).
- `≥` (**greater than or equal to**): at least (`x ≥ 10` includes `10`).

Watch everyday wording carefully: *"at least 10"* means `10` or more (`x ≥ 10`), whereas *"more than 10"* means strictly above `10` (`x > 10`). Checking whether the boundary value itself satisfies the rule prevents most translation mistakes.

[interactive element]

---

## Visualizing Solutions on a Number Line

[Prompt Wrap Start]
Because an inequality usually allows infinitely many numbers, listing them all is impossible—so we draw them instead. Prompt: How can a single circle on a number line tell you whether the endpoint is invited to the solution or left outside?
[Prompt Wrap End]

A **number line graph** displays every real-number solution at once:
- Use an **open circle** (`○`) for strict inequalities (`<` or `>`) to show the boundary number is *not* included.
- Use a **closed (filled) circle** (`●`) for inclusive inequalities (`≤` or `≥`) to show the boundary number *is* included.
- Shade and draw an arrow toward the side containing valid values.

For `x > 3`, place an open circle at `3` and shade to the right (`3.1, 4, 10, ...` work; `3` does not). For `x ≤ -1`, place a closed circle at `-1` and shade to the left (`-1, -2, -5.5, ...` work).

[interactive element]

---

## Solving Linear Inequalities Step by Step

[Prompt Wrap Start]
Solving an inequality feels almost identical to solving an equation—you isolate the variable while keeping the comparison true. Prompt: If you add 7 to both sides of 5 < 9, does the left side stay smaller than the right side?
[Prompt Wrap End]

Adding or subtracting the same number on both sides shifts both values equally, preserving the inequality direction. Multiplying or dividing by any *positive* number stretches or shrinks both sides equally, also preserving the direction.

Worked example: solve `3x - 4 ≤ 11`.
1. Add `4` to both sides: `3x ≤ 15`.
2. Divide both sides by `3` (positive): `x ≤ 5`.

Test a number inside the solution (`x = 2`): `3(2) - 4 = 2 ≤ 11` (true). Test a number outside (`x = 6`): `3(6) - 4 = 14 ≤ 11` (false). Checking a test point takes three seconds and catches arithmetic slips immediately.

[interactive element]

---

## The Negative Flip Rule Explained

[Prompt Wrap Start]
There is one famous twist where an inequality sign suddenly reverses direction. Prompt: Starting from 2 < 5, what happens to their positions on a number line when you multiply both numbers by -1?
[Prompt Wrap End]

Look at `2 < 5`. On a number line, `2` sits to the left of `5`. Multiply both sides by `-1`: you get `-2` and `-5`. Now `-5` sits to the *left* of `-2`, which means `-2 > -5`! Multiplying or dividing by a **negative** number reflects values across zero, reversing their order.

Rule: **Whenever you multiply or divide both sides of an inequality by a negative number, reverse the inequality symbol.**

Worked example: solve `-2x > 6`.
- Divide both sides by `-2` and flip `>` to `<`:
- `x < -3`.

Check `x = -4`: `-2(-4) = 8 > 6` (true!). Had you forgotten to flip, `x > -3` would test `x = 0` and falsely claim `0 > 6`.

[interactive element]

---

## Compound Inequalities and Safe Operating Ranges

[Prompt Wrap Start]
Many real systems have both a floor and a ceiling—too low fails, and too high fails too. Prompt: How can you write "between 18°C and 24°C inclusive" in a single mathematical statement?
[Prompt Wrap End]

A **compound inequality** joins two conditions:
- **"And" (intersection)** requires *both* to hold, such as a greenhouse temperature staying within `18 ≤ T ≤ 24`. On a number line, this graphs as the segment between `18` and `24` with closed endpoints.
- **"Or" (union)** triggers if *either* holds, such as a sensor warning when `T < 10` or `T > 35`, graphing as two outward rays.

Worked example: solve `-3 < 2x + 1 ≤ 9`. Subtract `1` from all three parts (`-4 < 2x ≤ 8`), then divide by `2` to get `-2 < x ≤ 4`.

[interactive element]

---

## Inequalities in Two Variables

[Prompt Wrap Start]
What if your constraint balances two choices—like buying snacks and drinks under one fixed budget? Prompt: If apples cost $2 each and granola bars cost $3 each with a $12 limit, what combinations of (a, g) are affordable?
[Prompt Wrap End]

A two-variable linear inequality such as `2a + 3g ≤ 12` divides the coordinate plane into a **feasible region** and an infeasible region:
1. Graph the **boundary line** `2a + 3g = 12`—use a **solid line** for `≤` or `≥` (boundary included) and a **dashed line** for `<` or `>` (boundary excluded).
2. Pick a **test point** not on the line, such as `(0, 0)`: `2(0) + 3(0) = 0 ≤ 12` is true, so shade the side containing `(0, 0)`.

Every point `(a, g)` in the shaded non-negative region—such as `(3, 2)` costing $12 or `(1, 1)` costing $5—satisfies the budget.

[interactive element]

---

## Feasibility, Tradeoffs, and Decision Boundaries

[Prompt Wrap Start]
Real-world planning often means satisfying multiple constraints at once—time, money, weight, and energy. Prompt: When you are right on the boundary line of a budget inequality, what tradeoff do you face if you want one more unit of x?
[Prompt Wrap End]

Points strictly *inside* a feasible region leave spare slack (unspent money or unused weight capacity). Points *on* the boundary line use the full limit—gaining more of one resource forces you to give up some of the other according to the boundary's slope.

In `2a + 3g ≤ 12`, rewriting as `g ≤ -(2/3)a + 4` shows the exact tradeoff: every `3` extra apples cost `2` granola bars. By combining inequalities with linear functions, engineers, schedulers, and economists map out every valid option before choosing the best one.

[interactive element]
