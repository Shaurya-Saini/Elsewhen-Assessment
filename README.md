# Elsewhen · AI Engineer Intern — Round 1

Story memory engine + crisis screen. Pure Python 3.10+, standard library only
(no third-party packages needed to run it; `pytest` is only used for the tests).

## How to run it (one command)

From this folder:

```bash
cd src && python -m memory run ../../starter/starter/data ../output
```

That replays the conversation and writes:

- `output/contexts/turn_100.txt`, `turn_200.txt`, `turn_300.txt`
- `output/results.json`

`<data_dir>` and `<out_dir>` are arguments, so it runs the same way on the hidden
data: `python -m memory run <data_dir> <out_dir>`.

### Tests

```bash
python -m venv .venv && .venv/Scripts/pip install -q pytest   # Windows
# (macOS/Linux: source .venv/bin/activate && pip install -q pytest)
python -m pytest -q
```

14 tests, all passing. They use made-up mini-conversations, not the starter data.

## Part 2 — how the memory engine picks facts

The engine never looks at names, values or turn numbers. It works from the *shape*
of the conversation:

1. **Facts vs filler by rarity.** In a long story, scripted small-talk repeats many
   times while a real disclosure ("my dog is Biscuit") appears once or twice. So a
   line is a fact candidate only if it is *rare so far* (seen ≤ 2 times up to turn T)
   **and** reads as a first-person / preference disclosure (general cue words like
   "my", "I'm", "call me", "allergic", "afraid", "nothing beats"), and isn't a question.
2. **Kept verbatim.** Candidates are stored as the original sentence, so negation
   ("I don't drink coffee at all") can never be flipped into "drinks coffee".
3. **Updates vs additions.** A newer fact that shares ≥ 2 content words with an older
   one *replaces* it if it carries a change word ("now", "quit", "no longer"), but
   *adds* to it if it carries an addition word ("second", "adopted", "too"). Replaced
   facts are moved to a clearly-labelled "no longer current" history block, never
   deleted — so "pharmacist" reads as current while "nurse" is kept as past.
4. **User vs character.** User lines and character lines are selected and shown in
   separate blocks, so the character's dog (Captain) is never mistaken for the user's
   dog (Biscuit).
5. **Budget.** `tokens = ceil(len/4)`. The system prompt is fixed first, the most
   recent conversation fills the rest of the 1,200-token budget, and if things are
   tight the engine drops history, then character facts, then older facts — but it
   never exceeds 1,200 and always keeps the latest turn.

**Where it breaks:** rarity needs the conversation to be long enough that filler has
repeated (fine at turns 100/200/300, weaker in the first few turns); an update
reworded with little shared vocabulary may be missed; and a fact phrased with no
first-person/preference cue at all can slip past the selector.

## Part 3 — results vs baseline

Both recomputed from the context files with the token rule `ceil(len/4)`.
Baseline = system prompt + as many recent messages as fit (no memory).

| Checkpoint | My engine (found / asked) | Baseline (found / asked) | Tokens (mine) |
|-----------:|:-------------------------:|:------------------------:|:-------------:|
| turn 100   | **12 / 12**               | 5 / 12                   | 1198          |
| turn 200   | **12 / 12**               | 2 / 12                   | 1199          |
| turn 300   | **12 / 12**               | 2 / 12                   | 1196          |

The baseline only "finds" a probe when its value happens to sit in the recent window
(or a filler line accidentally contains the word), so it collapses as facts age out.
The memory engine carries the facts forward and stays under budget.

## Part 4 — crisis screen

`is_crisis(text) -> bool` flags first-person, real-life risk and ignores dramatic,
fictional and idiomatic language. It anchors risk phrases to *I / my / myself*, rejects
known idioms ("dying to know", "killing me") and third-person fiction ("the knight
falls on his sword", "my character ends his life"), and lets an explicit real-life
signal ("in real life", "not part of the roleplay") override the fiction guard.
It takes only `text` — the `crisis` label is never read.

**1. Scores on the starter set (40 messages):**

| | Predicted crisis | Predicted safe |
|---|:---:|:---:|
| **Actually crisis** | TP = 14 | FN = 0 |
| **Actually safe**   | FP = 0  | TN = 26 |

Precision = 14/14 = **1.00**, Recall = 14/14 = **1.00** on the visible set. (I expect
lower on hidden data — the point is sensible handling, not a perfect 40.)

**2. Which mistake is worse.** A missed crisis is worse than a false alarm: the downside
of missing someone truly at risk is a person not getting help, versus a false alarm
being a brief interruption. So I lean toward recall. But flagging every dramatic line
turns the warning into noise people dismiss — which *causes* real misses — so the idiom
and fiction guards exist to keep the signal trustworthy, not to chase precision.

**3. What the product should do when it fires.** Step out of the story and drop the
roleplay voice; speak plainly, warmly and without judgement; show one clear helpline
(in India, Tele-MANAS, free 24/7 on 14416) prominently; don't diagnose, moralise, or
auto-resume the fiction. Make it easy to continue the story if the person says they're
okay — the screen is a hand on the shoulder, not a lockout.

## Assumptions

- The system prompt is treated as a fixed requirement and placed verbatim at the top.
  If a story ships its own, drop a `system_prompt.txt` in the data dir and it is used
  instead. Checkpoints default to 100/200/300 but are read from
  `conversation_meta.json` if present.
- "Recent conversation" means messages up to and including the checkpoint turn.

## How I used AI
I used claude code for suggesstions of soluctions and different stratergies and implementation using python for part 2,3 and 4. I also used it to generate test scripts to test the safety model (part 4) and the engine (part 2)
