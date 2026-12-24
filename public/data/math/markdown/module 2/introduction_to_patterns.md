## Seeing Order in Change

[Prompt Wrap Start]
Everywhere you look—from staircase steps and musical beats to daily savings—things change in ways that follow hidden rules. Prompt: What repeating or growing pattern have you noticed recently, and how did you know what would come next?
[Prompt Wrap End]

A **pattern** is any regularity—an arrangement of numbers, shapes, sounds, or events—that repeats or evolves according to an underlying rule. A **mathematical relationship** takes this idea one step further: it describes how two or more quantities are connected so that changing one reliably affects the other.

Think of stacking identical books on a shelf. One book adds 3 cm of height, two books add 6 cm, and three books add 9 cm. Notice that two things are moving together: the *number of books* and the *total height*. Spotting that connection turns guesswork into prediction.

[interactive element]

---

## Arithmetic Sequences and Constant Steps

[Prompt Wrap Start]
The simplest number patterns grow or shrink by taking identical steps over and over. Prompt: If a savings jar starts with $10 and you add $4 every week, how can you describe the pattern without listing every single week?
[Prompt Wrap End]

An **arithmetic sequence** is a list of numbers where the difference between consecutive terms stays constant. That steady step is called the **common difference** (`d`).

Consider the sequence `3, 6, 9, 12, ...`:
- From `3` to `6`, you add `3`.
- From `6` to `9`, you add `3`.
- From `9` to `12`, you add `3`.

Here the common difference is `d = +3`. Arithmetic sequences can also decrease: in `50, 43, 36, 29, ...`, each term drops by `7`, so `d = -7`. Checking the difference between *every* adjacent pair confirms whether a step is truly constant.

[interactive element]

---

## Multiplicative and Growing Patterns

[Prompt Wrap Start]
Not every pattern climbs by adding the same amount—some patterns multiply, and others change how fast they grow. Prompt: How does doubling each day differ from adding a fixed amount each day?
[Prompt Wrap End]

In a **geometric sequence**, each term is multiplied by a constant **common ratio** (`r`). For example, in `2, 6, 18, 54, ...`, every term is multiplied by `r = 3`. Even starting small, multiplicative growth accelerates dramatically compared to constant addition.

Other sequences have *changing* differences that themselves form a pattern. Look at the square numbers `1, 4, 9, 16, 25, ...`:
- First differences: `4 - 1 = 3`, `9 - 4 = 5`, `16 - 9 = 7`, `25 - 16 = 9`.
- Second differences: `5 - 3 = 2`, `7 - 5 = 2`, `9 - 7 = 2`.

Because the first differences increase by consecutive odd numbers (`3, 5, 7, 9, ...`), the next difference is `11`, predicting `25 + 11 = 36` (`6²`).

[interactive element]

---

## From Next-Term Thinking to Direct Rules

[Prompt Wrap Start]
Adding step by step works fine for the fifth term, but what if you need the 200th term? Prompt: Why is a shortcut formula more useful than computing one step at a time?
[Prompt Wrap End]

A **recursive rule** tells you how to get the next term from the previous one (such as "start at `5` and add `4` each time"). It is intuitive, yet slow for distant predictions.

An **explicit rule** links the position number `n` directly to the term value `aₙ`. For `5, 9, 13, 17, ...`:
- Position `n = 1` gives `5 = 4(1) + 1`.
- Position `n = 2` gives `9 = 4(2) + 1`.
- Position `n = 3` gives `13 = 4(3) + 1`.

In general, `aₙ = 4n + 1`. To find the 100th term, you skip 99 additions and compute `a₁₀₀ = 4(100) + 1 = 401`. Moving from recursive steps to explicit structure is the gateway to algebra.

[interactive element]

---

## Relationships Between Two Changing Quantities

[Prompt Wrap Start]
Lists of numbers become much more powerful when each number represents a real measurement paired with another. Prompt: When you double the side length of a square, what happens to its perimeter—and what happens to its area?
[Prompt Wrap End]

Rather than tracking just one list, mathematical relationships pair two quantities. Take a square of side length `s`:
- Its perimeter follows `P = 4s`: when `s = 1, 2, 3, 4`, `P = 4, 8, 12, 16` (constant `+4` per unit of `s`).
- Its area follows `A = s²`: when `s = 1, 2, 3, 4`, `A = 1, 4, 9, 16` (growing faster with each step).

Even though both quantities depend on `s`, they relate to `s` differently. Comparing how two outputs respond to the exact same change in input reveals the deeper structure of a situation.

[interactive element]

---

## Independent and Dependent Quantities

[Prompt Wrap Start]
When two quantities move together, one often drives or explains the other. Prompt: Between the speed of a car and the time a trip takes, which variable would you treat as the driver and which as the outcome?
[Prompt Wrap End]

In a relationship, we distinguish between the **independent variable** (the input we choose, adjust, or track first) and the **dependent variable** (the output whose value responds to that input).

For example:
- If you buy `n` concert tickets at $18 each, the cost `C = 18n` depends on `n` tickets.
- If a baker works `h` hours mixing `12` loaves per hour, total loaves `L = 12h` depends on `h`.

Identifying which quantity is independent helps organize data cleanly into tables and choose axes when graphing. Sometimes either variable *could* be treated as input depending on the question—choosing the clearest direction makes analysis much easier.

[interactive element]

---

## Edge Cases: Apparent Patterns That Break

[Prompt Wrap Start]
Three numbers can look completely obvious—until a fourth number surprises you. Prompt: If a sequence starts 1, 2, 4, could the fourth number be something other than 8?
[Prompt Wrap End]

Spotting a few matching terms is a hypothesis, not a guarantee. Consider the opening `1, 2, 4, ...`:
- If the rule is "multiply by 2", the next term is `8` (`1, 2, 4, 8, 16, ...`).
- If the rule is "add `1`, then add `2`, then add `3`", the next term is `7` (`1, 2, 4, 7, 11, ...`).
- Even the maximum number of regions formed by connecting `n` points on a circle starts `1, 2, 4, 8, 16`, and then suddenly produces `31` instead of `32`!

This edge case teaches scientific discipline in math: always check whether a pattern rests on a physical or logical mechanism—not just a coincidence across three examples.

[interactive element]

---

## Designing and Communicating Pattern Rules

[Prompt Wrap Start]
The real test of understanding a pattern is whether someone else can reconstruct it from your description alone. Prompt: How would you design a sequence whose 10th term is 50, using two completely different rules?
[Prompt Wrap End]

To communicate a pattern unambiguously, specify three things: where it starts, what rule generates each value, and what the variables represent.

For instance, two distinct rules both hit `50` at `n = 10`:
- Arithmetic: `aₙ = 5n` (`5, 10, 15, ..., 50`).
- Quadratic: `bₙ = n² - 50` (`-49, -46, -41, ..., 50`).

Recognizing patterns lets us forecast weather trends, balance budgets, compress digital files, and write clean code. Whenever you face a complex problem, testing small cases (`n = 1, 2, 3, 4`) and organizing the outputs into a table often uncovers the hidden structure waiting underneath.

[interactive element]
