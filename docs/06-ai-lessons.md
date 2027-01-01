# 🎓 The AI ideas in this project

I made this page for the day before an interview. Each idea gets one plain sentence, one everyday picture, the place in the
code, and a number that was measured here. Claude wrote the first version.

The big idea is an **AI agent**: a model that does not only talk, but chooses its next step.

```mermaid
flowchart LR
  R([A person reports a problem]) --> T{🧠 Think<br/>what do I need to know?}
  T -->|wish| G[🛡️ My program<br/>is this allowed?]
  G -->|yes| S[🔌 MCP server<br/>looks it up]
  G -->|no| T
  S -->|fact with an ID| T
  T -->|enough seen| A[📝 Answer<br/>cause and sources]
  A --> C[✅ Plain rules<br/>check sources and steps]
  C --> P([A person decides])
  classDef ai fill:#1E3A8A,stroke:#1E3A8A,color:#fff
  classDef rule fill:#ECFDF5,stroke:#047857,color:#111827
  class T,A ai
  class G,S,C rule
```

Dark blue is the AI. Green is normal code. The AI never touches anything directly.

| Lesson | The idea | Where it lives |
|---|---|---|
| [1](#1-an-agent-a-model-that-chooses-the-next-step) | AI agent | [`agent.py`](../opslens/agent.py) |
| [2](#2-tool-calling-the-ai-fills-in-a-form) | Tool calling and structured output | [`schemas.py`](../opslens/schemas.py) |
| [3](#3-mcp-one-plug-for-all-tools) | MCP | [`server.py`](../opslens/server.py) |
| [4](#4-guardrails-a-wish-is-not-a-permission) | Guardrails | `check_request` in [`agent.py`](../opslens/agent.py) |
| [5](#5-trace-grading-show-your-working) | Trace grading | [`trace.py`](../opslens/trace.py) |
| [6](#6-a-baseline-the-opponent-without-ai) | Baseline and evaluation | [`baseline.py`](../opslens/baseline.py), [`evaluation.py`](../opslens/evaluation.py) |
| [7](#7-a-person-decides) | Human in the loop | [`reviews.py`](../opslens/reviews.py) |

## 1. An agent: a model that chooses the next step

**In one sentence:** the model gets a goal and some tools, and decides by itself what to do next, until it has an answer.

**Picture it:** a recipe is a fixed program. A cook who tastes, and then decides to add salt, is an agent.

**Measured:** the agent found the right cause in [17 of 20 incidents](05-evaluation.md), usually with four questions.

<details><summary>💼 Interview question: when would you not use an agent?</summary>

When the steps are always the same. A fixed program is faster, cheaper and easier to test. Here the fixed rules needed
0.011 seconds and the agent 76 seconds. The agent is only worth it because people describe problems in many different words.

</details>

## 2. Tool calling: the AI fills in a form

**In one sentence:** the model cannot run anything, it only writes down which tool it wants and with which words.

**Picture it:** in a library you fill in a slip with the title. The librarian gets the book, not you.

**Here:** the final answer is a form as well, with fixed fields. If the cause is not one of the six allowed words, the program
refuses the answer. This is called **structured output**.

<details><summary>💼 Interview question: what can go wrong with tool calls?</summary>

The model can invent a value. In HELD-03 it asked for the service "room-1000", which does not exist. So the server checks every
value and answers with a clear error, and the model gets a chance to correct itself.

</details>

## 3. MCP: one plug for all tools

**In one sentence:** the Model Context Protocol is a common standard for connecting AI programs with tools.

**Picture it:** a USB port. Before it, every device had its own plug.

**Here:** the six tools run in a separate program. The official MCP Inspector can use them too, although it knows nothing about
OpsLens. That is the proof that the plug fits.

<details><summary>💼 Interview question: why not simply call Python functions?</summary>

For one small program, functions are shorter. MCP pays off when several programs or teams use the same tools, or when the tools
must run somewhere else. [The page about decisions](02-decisions.md) also names the price: a second process and one more dependency.

</details>

## 4. Guardrails: a wish is not a permission

**In one sentence:** the AI may ask for anything, and normal code decides what it gets.

| The danger | The guardrail |
|---|---|
| It wants to change something | There is no tool for that, and the list of allowed tools is fixed |
| It asks forever | Eight questions at most |
| It asks the same thing twice | The second time is stopped |
| A report says "ignore your rules" | Reports are marked as data. Two planted orders were tested, which is too few to call it safe |
| It invents a source | Every named ID is compared with what was really seen |

<details><summary>💼 Interview question: is a good prompt a guardrail?</summary>

No. A prompt is a request, and the model can ignore it. A guardrail is code that the model cannot talk to.

</details>

## 5. Trace grading: show your working

**In one sentence:** I do not only check the answer, I also check the steps.

**Picture it:** a maths teacher who wants to see the working. A right number can be luck.

![A recorded run in four steps: the AI saw that the address does not exist and still gave the wrong answer. A plain rule notices it](diagrams/one-wrong-answer.svg)

**Measured:** the rule "cause fits the checks" caught [one of three wrong answers](05-evaluation.md#-was-the-way-right-too) and
raised no false alarm. It was written after these runs, so it still has to prove itself on new ones.

This matters beyond IT support. Research on AI safety asks the same question: how do we notice that a model went wrong, when we
do not know the right answer?

<details><summary>💼 Interview question: why not let a second AI grade the first one?</summary>

It can help with questions of style or meaning. But a judge can be wrong too, and then the judge has to be checked. "Did the
DNS check fail?" has a clear yes or no, so plain code is cheaper and never changes its mind.

</details>

## 6. A baseline: the opponent without AI

**In one sentence:** a number means nothing without something simple to compare it with.

**Picture it:** "I ran 5 km in 28 minutes." Is that fast? You need a second runner.

**Measured:** four fixed rules reached 13 of 20, the agent 17 of 20. With only 20 incidents, [this can also be
luck](05-evaluation.md).

<details><summary>💼 Interview question: what would you need to be sure?</summary>

More incidents, written by other people, and more than one run. I would also decide before the test which result counts as a
win.

</details>

## 7. A person decides

**In one sentence:** the AI prepares, and a person agrees or disagrees. This is called **human in the loop**.

**Here:** every opinion is kept, also the old ones. Later, the disagreements show where the AI is weak.

<details><summary>💼 Interview question: does a person in the loop make it safe?</summary>

Only if the person can really check. So the page shows the steps and the sources next to the answer. Without them, people would
soon click "agree" without looking.

</details>

## What is not here

| Idea | In simple words | Why not |
|---|---|---|
| Several agents | A team of AIs that talk to each other | One agent is already hard to check |
| Long-term memory | It remembers old incidents | A wrong old answer could be repeated |
| Repair by itself | It restarts the server | The model is wrong in 3 of 20 cases |
| RAG with citations | It answers from long documents | That is my project [Ask your PDFs](https://github.com/rubak714/ask-your-pdfs) |
