## Four Lenses on One Relationship

[Prompt Wrap Start]
Imagine describing a melody with sheet music, a waveform graph, a list of note frequencies, or spoken words—all four capture the exact same song differently. Prompt: Why might seeing a mathematical relationship in four different formats reveal something a single format hides?
[Prompt Wrap End]

In mathematics, relationships are commonly examined through four complementary lenses:
1. **Verbal descriptions** explain the story and units in plain language.
2. **Tables** display exact input-output pairs side by side.
3. **Graphs** reveal overall shape, direction, and intersections at a glance.
4. **Equations** state the exact rule in compact algebraic form.

Mastering **multiple representations** means translating smoothly between all four views. Each view highlights a different aspect of the exact same underlying truth.

[interactive element]

---

## Tables: Precision and Rate Detection

[Prompt Wrap Start]
A well-organized table lets you look up exact values without estimating from a picture—and check whether a relationship is truly linear. Prompt: If x jumps from 0 to 2 to 5 to 9 in a table, how can you still tell whether the rate of change is constant?
[Prompt Wrap End]

A **table of values** pairs inputs (`x`) with outputs (`y`). To test linearity, don't just look at whether `y` goes up—compare the ratio `Δy / Δx` across *every* interval:

- `(0, 4)` to `(2, 10)`: `Δy / Δx = (10 - 4) / (2 - 0) = 6 / 2 = 3`.
- `(2, 10)` to `(5, 19)`: `Δy / Δx = (19 - 10) / (5 - 2) = 9 / 3 = 3`.
- `(5, 19)` to `(9, 31)`: `Δy / Δx = (31 - 19) / (9 - 5) = 12 / 4 = 3`.

Even with uneven `x`-steps, the rate stays `3` every time, proving the relationship is linear.

[interactive element]

---

## Graphs: Seeing Shape, Trend, and Intersections

[Prompt Wrap Start]
Numbers in a table can feel static, whereas plotting them on axes immediately shows momentum and turning points. Prompt: How does looking at two graphed lines help you compare two options faster than reading two tables?
[Prompt Wrap End]

A **coordinate graph** turns pairs `(x, y)` into spatial geometry:
- Straightness confirms constant rate of change; curves expose acceleration or slowing.
- Steepness lets you visually rank rates without calculating first.
- Where a line crosses the `y`-axis marks the starting value `(0, b)`.
- Where two lines **intersect** shows the exact **break-even point** where both relationships give the same output for the same input.

Graphs excel at global insight—showing trends, comparisons, and crossings in one picture.

[interactive element]

---

## Equations: Compact Rules for Any Input

[Prompt Wrap Start]
A table can only list a handful of rows, and a graph runs off the edge of the page—yet a short equation covers every possible number. Prompt: Why is y = 3x + 4 more powerful than a five-row table of the same points?
[Prompt Wrap End]

An **equation** compresses an infinite set of input-output pairs into a single rule. From our earlier table (`m = 3` and `(0, 4)` gives `b = 4`), we write `y = 3x + 4`.

Want `x = 1,000`? A table and a standard graph won't reach that far, but the equation immediately evaluates `y = 3(1,000) + 4 = 3,004`. Want to work backward to find where `y = 79`? Solve `3x + 4 = 79` to get `x = 25`. Equations support exact computation and symbolic manipulation.

[interactive element]

---

## Verbal Descriptions: Anchoring Symbols in Meaning

[Prompt Wrap Start]
Without words and units, y = 3x + 4 is just abstract ink—adding context turns it into a real story. Prompt: What two completely different real-world stories could share the exact same equation y = 3x + 4?
[Prompt Wrap End]

A **verbal description** attaches real units and meaning to `m`, `b`, `x`, and `y`:
- *Story 1*: A bakery charges a $4 box fee plus $3 per cupcake (`x` cupcakes, `y` dollars).
- *Story 2*: A bamboo shoot starts `4` cm tall and grows `3` cm each day (`x` days, `y` cm).

Verbal framing guards against nonsense answers—reminding you whether `x = 2.5` cupcakes makes sense or whether `y` should be measured in dollars or centimeters.

[interactive element]

---

## Translating Fluently Between Representations

[Prompt Wrap Start]
Suppose someone hands you only two points on a graph—can you rebuild the table, equation, and story from scratch? Prompt: How do you find the starting value b if the given points don't include x = 0?
[Prompt Wrap End]

Practice a full round-trip conversion starting from two graphed points `(2, 11)` and `(5, 20)`:
1. **Find slope**: `m = (20 - 11) / (5 - 2) = 9 / 3 = 3`.
2. **Find y-intercept**: Substitute `(2, 11)` into `y = 3x + b`: `11 = 3(2) + b`, so `b = 5`.
3. **Equation**: `y = 3x + 5`.
4. **Table**: `(0, 5)`, `(1, 8)`, `(2, 11)`, `(3, 14)`, `(5, 20)`.
5. **Story**: A `5`-liter bucket fills at `3` liters per minute.

Moving confidently in any direction—graph to equation, table to story, story to graph—cements deep fluency.

[interactive element]

---

## Choosing the Right Representation for the Question

[Prompt Wrap Start]
Just like a carpenter picks between a hammer and a saw, problem solvers pick the representation that fits the question best. Prompt: If you need to spot when two competing plans switch places, would you reach first for a table, a graph, or an equation?
[Prompt Wrap End]

Each lens shines for different tasks:
- Need **exact lookup** of specific irregular measurements? Use a **table**.
- Need to **spot trends, symmetry, or rough crossings** quickly? Use a **graph**.
- Need **exact predictions, large extrapolations, or inverse solving**? Use an **equation**.
- Need to **explain decisions and assumptions** to teammates? Use a **verbal description**.

Skilled modelers often start with a graph for intuition, build an equation for precision, and report conclusions in plain words backed by key table values.

[interactive element]

---

## Misleading Visuals and Incomplete Views

[Prompt Wrap Start]
Every representation has blind spots—a sneaky graph scale or a cherry-picked table can tell a misleading story. Prompt: How could two graphs of the exact same data make a tiny change look dramatic on one chart and flat on another?
[Prompt Wrap End]

Cross-checking representations protects you from traps:
- **Truncated graph axes**: Starting a `y`-axis at `98` instead of `0` can make a change from `99` to `101` look like a rocket launch! Always inspect axis scales and labels.
- **Sparse tables**: Checking only `x = 0` (`y = 0`) and `x = 2` (`y = 4`) fits both `y = 2x` and `y = x²`. Two points alone cannot distinguish a line from a curve unless you already know the mechanism is linear.

Pairing multiple views turns isolated numbers into verified understanding.

[interactive element]
