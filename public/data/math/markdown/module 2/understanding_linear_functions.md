## What Makes a Relationship Linear?

[Prompt Wrap Start]
Imagine walking on a flat treadmill at a steady 4 kilometers per hour—every hour adds the exact same distance. Prompt: How can you tell just by looking at numbers or a graph whether a change is happening at a steady pace?
[Prompt Wrap End]

A relationship is **linear** when one quantity changes at a **constant rate** relative to another. Equal changes in the input always produce equal changes in the output. When plotted on a coordinate plane, every point produced by a linear relationship lies along a single straight line.

Consider a water tank filling at `5` liters per minute, starting with `10` liters already inside:
- At `0` min: `10` L
- At `1` min: `15` L
- At `2` min: `20` L
- At `5` min: `35` L

Notice that every `1`-minute step adds `5` liters, and every `3`-minute step adds `15` liters. That unchanging rate is the signature of linearity.

[interactive element]

---

## Rate of Change and Slope

[Prompt Wrap Start]
Two ramps can both be straight, yet one feels gentle while the other is steep. Prompt: How could you use a single number to measure and compare the steepness of two different lines?
[Prompt Wrap End]

The **slope** of a line, usually denoted `m`, measures its **rate of change**—how much the vertical output `y` changes for each `1`-unit increase in the horizontal input `x`.

Think of slope as a ratio of vertical change ("rise") to horizontal change ("run"):

`m = (change in y) / (change in x)`

Suppose a drone climbs `12` meters vertically while moving `4` meters horizontally. Its slope is `m = 12 / 4 = 3`. That means for every `1` meter forward, the drone rises `3` meters. A line with slope `3` is steeper than a line with slope `0.5`, because `y` responds six times faster per unit of `x`.

[interactive element]

---

## Finding Slope Between Any Two Points

[Prompt Wrap Start]
You don't need a full table or a ruler to measure a line's steepness—any two distinct points on the line lock it down completely. Prompt: Why do any two points on the same straight line always produce the exact same slope?
[Prompt Wrap End]

Given any two points `(x₁, y₁)` and `(x₂, y₂)` on a line (with `x₂ ≠ x₁`), the **slope formula** calculates the rate of change directly:

`m = (y₂ - y₁) / (x₂ - x₁)`

Worked example: find the slope through `(2, 5)` and `(6, 17)`.
1. Change in `y`: `17 - 5 = 12`.
2. Change in `x`: `6 - 2 = 4`.
3. Divide: `m = 12 / 4 = 3`.

What if you reverse the order of the points? `(5 - 17) / (2 - 6) = -12 / -4 = 3`. The sign cancels cleanly as long as you subtract both `y` and `x` in the *same* order.

[interactive element]

---

## The Starting Value: Understanding the y-Intercept

[Prompt Wrap Start]
Knowing how fast a quantity grows isn't enough unless you also know where it begins. Prompt: If two runners sprint at the exact same speed, how can one still stay ahead of the other?
[Prompt Wrap End]

The **y-intercept**, denoted `b`, is the `y`-value where a line crosses the vertical `y`-axis—meaning the exact point `(0, b)` where the input `x = 0`.

In practical situations, `b` represents an **initial value** or fixed starting amount before any change accumulates:
- A repair technician charges a $45 visit fee before any labor begins (`b = 45`).
- A candle starts `18` cm tall when first lit (`b = 18`).
- A proportional relationship passing through the origin `(0, 0)` has `b = 0`.

Changing `b` slides the entire line up or down without tilting its steepness at all.

[interactive element]

---

## Slope-Intercept Form: y = mx + b

[Prompt Wrap Start]
Once you know the starting point and the steady step size, you can write the entire line in a single compact equation. Prompt: What does each symbol in y = mx + b tell you before you even plot a point?
[Prompt Wrap End]

The **slope-intercept form** of a linear function is:

`y = mx + b`

Here `m` is the slope (rate of change) and `b` is the `y`-intercept (value when `x = 0`).

Worked example: a bike-share service charges a $4 unlock fee plus $2.50 per hour.
- Starting cost at `0` hours: `b = 4`.
- Rate per hour: `m = 2.5`.
- Equation: `y = 2.5x + 4`.

For a `4`-hour ride, substitute `x = 4`: `y = 2.5(4) + 4 = 10 + 4 = 14`, or $14. Conversely, if your budget is $19, solving `19 = 2.5x + 4` gives `2.5x = 15`, so `x = 6` hours.

[interactive element]

---

## Positive, Negative, and Zero Slopes

[Prompt Wrap Start]
Not all straight lines climb uphill—some slide downward, and some stay completely flat. Prompt: What real-world situations produce a downward line or a flat horizontal line?
[Prompt Wrap End]

The sign of `m` immediately tells you the direction of change as `x` increases from left to right:
- **Positive slope (`m > 0`)**: `y` increases as `x` increases. Example: a phone battery charging at `+15%` per 10 minutes.
- **Negative slope (`m < 0`)**: `y` decreases as `x` increases. Example: a laptop battery draining at `-12%` per hour (`y = 100 - 12x`).
- **Zero slope (`m = 0`)**: `y` stays constant regardless of `x`. Example: an unlimited streaming plan costing $14 every month (`y = 0x + 14 = 14`), graphing as a horizontal line.

Reading the sign of `m` gives instant intuition before any arithmetic begins.

[interactive element]

---

## Edge Case: Vertical Lines and Undefined Slope

[Prompt Wrap Start]
A horizontal line has zero steepness, so what happens if a line stands straight up like a wall? Prompt: Why does the slope formula fail when two points have the same x-coordinate?
[Prompt Wrap End]

Consider a vertical line such as `x = 3`, passing through `(3, 1)` and `(3, 7)`. Plugging those points into the slope formula gives:

`m = (7 - 1) / (3 - 3) = 6 / 0`

Division by zero is mathematically **undefined**, so a vertical line has **undefined slope**—not zero slope! Furthermore, a vertical line cannot be written in `y = mx + b` form, and it is *not* a function because one input (`x = 3`) pairs with infinitely many outputs. Distinguishing `m = 0` (horizontal, valid function) from undefined slope (vertical, not a function) prevents a classic algebraic trap.

[interactive element]

---

## Spotting Linear vs. Nonlinear Behavior

[Prompt Wrap Start]
When is a straight-line model trustworthy, and when does nature curve away from it? Prompt: If a plant doubles in height every week, why will a straight line eventually give terrible predictions?
[Prompt Wrap End]

Compare three relationships over `x = 0, 1, 2, 3, 4`:
- `y = 3x + 2` gives `2, 5, 8, 11, 14` (differences: `+3, +3, +3, +3` — **linear**).
- `y = x² + 2` gives `2, 3, 6, 11, 18` (differences: `+1, +3, +5, +7` — **quadratic**).
- `y = 2ˣ` gives `1, 2, 4, 8, 16` (differences: `+1, +2, +4, +8` — **exponential**).

Linear models excel when rates stay steady—like uniform speed, simple interest, or unit pricing. Whenever a rate *itself* speeds up, slows down, or saturates, recognizing the shifting differences tells you to reach for a curved model instead.

[interactive element]
