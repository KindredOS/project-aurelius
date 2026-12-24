## The Input-Output Machine

[Prompt Wrap Start]
Think of a thermostat, a currency converter, or a recipe scaler: you feed in one value, follow a fixed rule, and get a predictable result. Prompt: What everyday devices or apps act like mathematical input-output machines?
[Prompt Wrap End]

A **function** works like a reliable rule-following machine: drop in an **input**, apply a clearly defined process, and receive a single **output**. Whether the rule multiplies by `1.8` and adds `32` (converting Celsius to Fahrenheit) or computes shipping weight fees, the key promise is consistency.

If you enter `20°C` today and get `68°F`, entering `20°C` tomorrow under the same rule must still return `68°F`. That predictability is why functions sit at the core of engineering, finance, and computer software.

[interactive element]

---

## What Makes a Rule a Function?

[Prompt Wrap Start]
Not every pairing of numbers qualifies as a function—some rules are ambiguous. Prompt: Why would a vending machine button be broken if pressing B4 sometimes gave water and sometimes gave juice?
[Prompt Wrap End]

By definition, a **function** is a relationship in which **each valid input corresponds to exactly one output**.

Compare two tables:
- **Valid function**: Input `1 → 5`, Input `2 → 8`, Input `3 → 8`. Notice that `2` and `3` share the output `8`—that is completely allowed! What matters is that `2` never gives *two different* outputs.
- **Not a function**: Input `2 → 8` and Input `2 → 11`. One input cannot split into conflicting outputs.

On a graph, this rule appears as the **vertical line test**: if any vertical line crosses a graph more than once, at least one `x`-value has multiple `y`-values, so the graph is not a function.

[interactive element]

---

## Independent vs. Dependent Variables

[Prompt Wrap Start]
In any input-output relationship, one variable plays the role of the cause or choice while the other reflects the consequence. Prompt: When calculating how much paint you need for a wall, which quantity is independent and which is dependent?
[Prompt Wrap End]

To model a situation cleanly, label the roles of your variables:
- The **independent variable** (often `x`) is the input you control, choose, or measure first—such as hours worked, wall area, or time elapsed.
- The **dependent variable** (often `y` or `f(x)`) is the output whose value depends on that input—such as wages earned, liters of paint needed, or height reached.

For example, in `P(a) = a / 10`, the liters of paint `P` depend on the wall area `a` in square meters. Naming which variable drives which keeps equations aligned with cause and effect.

[interactive element]

---

## Reading and Writing f(x)

[Prompt Wrap Start]
Seeing parentheses in f(x) often tricks people into thinking of multiplication, yet it means something completely different. Prompt: What advantage does writing f(x) = 2x + 3 have over writing y = 2x + 3?
[Prompt Wrap End]

In **function notation**, we write `f(x) = 2x + 3`, read aloud as *"f of x equals 2x plus 3."*
- `f` is the **name** of the function (the rule).
- `x` inside the parentheses marks the **input slot**.
- `f(x)` as a whole represents the **output value** for input `x`.

Crucial warning: `f(x)` does *not* mean `f` times `x`! Think of the parentheses as a labeled drawer holding the input. Writing `f(4) = 11` preserves both the input (`4`) and the output (`11`) in a single compact statement, whereas `y = 11` forgets what `x` produced it.

[interactive element]

---

## Evaluating Functions for Specific Inputs

[Prompt Wrap Start]
Evaluating a function is just substituting a concrete number—or even another expression—into every input slot. Prompt: If f(x) = 3x - 5, how do you work backward to find which input produces an output of 16?
[Prompt Wrap End]

Given `f(x) = 2x + 3`:
- Find `f(4)`: replace every `x` with `4`, giving `f(4) = 2(4) + 3 = 8 + 3 = 11`.
- Find `f(-2)`: replace `x` with `-2`, giving `f(-2) = 2(-2) + 3 = -4 + 3 = -1`.

You can also evaluate backward—finding the input from a target output. If `f(x) = 19`, set `2x + 3 = 19`:
1. Subtract `3`: `2x = 16`.
2. Divide by `2`: `x = 8`.

So `f(8) = 19`. Distinguishing "find `f(4)`" (plug in `x = 4`) from "solve `f(x) = 4`" (find `x` when output is `4`) is essential for problem solving.

[interactive element]

---

## Naming Multiple Functions Without Confusion

[Prompt Wrap Start]
Real decisions rarely involve just one formula—often you are comparing two competing plans, speeds, or costs at once. Prompt: How can naming functions after what they measure help you keep track of a complex problem?
[Prompt Wrap End]

Function notation lets us choose descriptive names like `C(t)` for cost over time or `D(s)` for braking distance at speed `s`. Suppose you compare two data plans for `g` gigabytes:
- Plan A: `A(g) = 20 + 4g`
- Plan B: `B(g) = 35 + 1.5g`

At `g = 4` GB: `A(4) = 36` ($36) and `B(4) = 41` ($41), so Plan A is cheaper.
At `g = 10` GB: `A(10) = 60` ($60) and `B(10) = 50` ($50), so Plan B wins.

Writing `A(10) > B(10)` communicates the comparison instantly without mixing up variables.

[interactive element]

---

## Domain and Range: Valid Inputs and Possible Outputs

[Prompt Wrap Start]
Even if an equation accepts any number mathematically, the real world often narrows down which inputs make sense. Prompt: If a function models the cost of buying t movie tickets, why can't t be 2.5 or -4?
[Prompt Wrap End]

The **domain** of a function is the set of all allowable input values, and the **range** is the set of all outputs the function can produce from that domain.

Consider a parking garage charging `P(h) = 5h` for `0 ≤ h ≤ 8` hours:
- Mathematically, `5h` works for any real number.
- Contextually, time cannot be negative and the garage caps daily stays at `8` hours, so the domain is `0 ≤ h ≤ 8` and the range is $0 to $40.
- For ticket sales `T(n) = 12n`, `n` must be a non-negative whole number (`0, 1, 2, ...`).

Checking domain and range keeps algebraic answers grounded in reality.

[interactive element]

---

## Composing and Testing Input-Output Models

[Prompt Wrap Start]
What happens when the output of one function immediately becomes the input of a second function? Prompt: If you apply a 20% store discount first and an 8% sales tax second, does order matter—and how would function notation show it?
[Prompt Wrap End]

Functions can chain together. Let `d(p) = 0.80p` apply a `20%` discount to price `p`, and let `t(p) = 1.08p` add `8%` tax.

For a $50 jacket:
- Discount first, then tax: `t(d(50)) = t(40) = 1.08(40) = $43.20`.
- Tax first, then discount: `d(t(50)) = d(54) = 0.80(54) = $43.20`.

Here multiplication commutes (`1.08 × 0.80 = 0.80 × 1.08`), though with a flat $10 coupon `c(p) = p - 10`, `t(c(50)) = $43.20` while `c(t(50)) = $44.00`! Testing concrete numbers reveals when order matters and turns function notation into a sharp analytical tool.

[interactive element]
