## Reading Stories Inside Equations and Graphs

[Prompt Wrap Start]
When you look at a distance-time graph or a monthly utility bill, you are really reading a timeline of events written in math. Prompt: What story does a distance-time graph tell if the line climbs steadily, flattens out for ten minutes, and then drops back toward zero?
[Prompt Wrap End]

Mathematical models are not just puzzles—they summarize real processes. **Interpreting a model** means translating its numbers, slopes, intercepts, and shapes back into physical events, costs, speeds, or quantities with proper units.

Instead of asking only *"What is `y` when `x = 4`?"*, interpretation asks *"What does `x = 4` mean here, and why does `y` change at this rate?"* That habit turns algebraic fluency into genuine real-world insight.

[interactive element]

---

## Decoding Slope with Units

[Prompt Wrap Start]
In pure algebra, slope is just a number like -15; in real life, slope always carries a unit rate like "liters per minute." Prompt: In the tank equation V(t) = 300 - 15t, what does -15 tell you is happening every single minute?
[Prompt Wrap End]

In context, **slope** always has compound units: `(units of y) per (unit of x)`.

Look at `V(t) = 300 - 15t`, where `V` is water volume in liters and `t` is time in minutes:
- The slope is `m = -15` **liters per minute**.
- The negative sign means water is *leaving* the tank (draining).
- Every `1` minute that passes, volume drops by `15` liters; over `4` minutes, it drops by `60` liters.

In a distance-time graph, slope represents **speed** (`km/h` or `m/s`): steeper segments mean faster travel, while negative slope means moving back toward the starting reference point.

[interactive element]

---

## Interpreting the y-Intercept and x-Intercept

[Prompt Wrap Start]
Every straight-line model has two special landmarks where one of the variables hits zero. Prompt: In our draining tank V(t) = 300 - 15t, what real events happen at the y-intercept and at the x-intercept?
[Prompt Wrap End]

The two intercepts anchor the start and finish of many real-world models:
- **y-intercept (`x = 0`)**: Gives the **initial value** before change starts. In `V(t) = 300 - 15t`, setting `t = 0` gives `V(0) = 300` liters—the tank starts with `300` liters.
- **x-intercept (`y = 0`)**: Gives when the output reaches zero. Solving `0 = 300 - 15t` gives `15t = 300`, so `t = 20` minutes—the exact time the tank runs empty!

Across contexts, intercepts reveal flat base fees, starting elevations, debt payoff dates, or zero-profit thresholds.

[interactive element]

---

## Piecewise Stories in Motion Graphs

[Prompt Wrap Start]
Real journeys rarely move at one unbroken speed—cars stop at lights, hikers rest, and delivery vans turn around. Prompt: On a graph showing distance from home over time, what does a completely horizontal segment mean?
[Prompt Wrap End]

When real motion changes pace over time, a **piecewise linear graph** strings together segments with different slopes:
- **Positive steep slope**: Moving away from the start quickly (`e.g., 60 km/h`).
- **Zero slope (flat horizontal line)**: Stopped! Time keeps advancing (`Δt > 0`) while distance stays unchanged (`Δd = 0`), so speed is `0`.
- **Negative slope**: Returning back toward the starting point (`distance from home` shrinks).

Reading each segment's slope and duration lets you reconstruct a complete trip log straight from a visual curve.

[interactive element]

---

## Fixed Costs vs. Variable Costs in Modeling

[Prompt Wrap Start]
Phone plans, catering quotes, and shipping invoices almost always split into two pieces: a one-time base charge plus a per-unit fee. Prompt: How do fixed costs and variable costs map onto b and m in y = mx + b?
[Prompt Wrap End]

Suppose a mobile plan costs $30 per month plus $0.10 per text message (`t`):
- **Fixed cost (`b = 30`)**: Charged even if `t = 0`.
- **Variable rate (`m = 0.10`)**: Scales linearly with usage `t`.
- **Model**: `C(t) = 30 + 0.10t`.

Now compare with a rival plan costing $42 flat with unlimited texts (`R(t) = 42`). Where do they tie? Solve `30 + 0.10t = 42`: `0.10t = 12`, so `t = 120` texts. Below `120` texts, `C(t)` is cheaper; above `120`, `R(t)` saves money.

[interactive element]

---

## Reasonable Domains and Model Limits

[Prompt Wrap Start]
Equations happily keep calculating forever, even after the real situation has stopped making sense. Prompt: What happens if you plug t = 30 minutes into our draining tank model V(t) = 300 - 15t?
[Prompt Wrap End]

Evaluate `V(30) = 300 - 15(30) = -150` liters. A tank cannot hold `-150` liters of water! The linear equation `V(t) = 300 - 15t` only describes reality on the **reasonable domain** `0 ≤ t ≤ 20` minutes; once the tank hits empty at `t = 20`, `V(t)` stays `0`.

Similarly, modeling a seedling's height for two weeks with `H(d) = 4 + 1.5d` works well early on, yet extrapolating to `d = 3,650` days (`10` years) would falsely predict a `55`-meter houseplant. Always check domain boundaries before trusting a prediction.

[interactive element]

---

## Real Data vs. Exact Functional Lines

[Prompt Wrap Start]
Outside textbooks, measurements of temperature, test scores, or fuel use almost never fall on a razor-sharp straight line. Prompt: Why do real measurements scatter slightly around a trend line, and how should that affect how confident we feel about predictions?
[Prompt Wrap End]

When plotting real-world data—such as outside temperature versus iced-tea sales—points cluster near a **line of best fit** rather than landing on it with zero error. Small variations come from weather shifts, measurement noise, or unmodeled factors.

Notice two vital cautions:
1. **Interpolation** (predicting *inside* the observed data range) is far more reliable than **extrapolation** (stretching far outside observed data).
2. **Correlation is not causation**: two quantities moving along a neat line might share a hidden third driver rather than causing each other directly.

[interactive element]

---

## Communicating Model Findings Clearly

[Prompt Wrap Start]
Calculations only change real decisions when people understand what the numbers mean and where the model's limits lie. Prompt: If you present a linear cost forecast to a team, what four details should always accompany your final number?
[Prompt Wrap End]

Strong quantitative communication always includes:
1. **Defined variables with units** (`t` in minutes, `C` in dollars).
2. **Interpreted slope and intercept** ("starts at $30 and rises $0.10 per text").
3. **Stated domain and assumptions** ("valid up to `1,000` units before bulk discounts kick in").
4. **Clear takeaway or decision rule** ("choose Plan A under `120` texts, Plan B above `120`").

When you pair accurate math with clear real-world interpretation, equations become practical tools for reasoning and decision-making.

[interactive element]
