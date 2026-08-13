# Chess Roast Arena

A fun little sandbox where two AI prompting strategies trash-talk chess positions and a judge picks the winner. One strategy fires off a single savage roast in one shot, the other takes its time — first scouting the position for concrete weaknesses, then writing a roast that actually uses them. An LLM judge settles the beef by comparing both roasts twice with the order flipped, so nobody wins just because they went first or wrote more words.

---

## Stack

- **Language:** Python 3.11+
- **LLM provider:** Google Gemini (`gemini-2.5-flash` by default)
- **Structured outputs:** Pydantic v2
- **Config:** pydantic-settings
- **Cache:** local disk, JSON per FEN/strategy pair
- **CLI:** argparse

---

## Setup

```bash
git clone https://github.com/Nazar570/chess-roast-arena.git
cd chess-roast-arena

python3 -m venv .venv
source .venv/bin/activate

pip install pydantic pydantic-settings google-genai
```

Set your key:

```bash
export GEMINI_API_KEY="..."
```

Or drop it in a `.env` file — `config.py` reads it automatically.

---

## How it works

Two independent strategies generate a roast for the same position:

| Strategy | Label | Approach |
|---|---|---|
| Zero-shot | `bobby` | One call: FEN in, roast out |
| Chain | `garry` | Two calls: extract concrete weaknesses first, then write a roast that references one of them |

```text
Position (FEN)
    │
    ├─→ bobby: single prompt → roast
    │
    └─→ garry: extract weaknesses → weakness list → roast referencing a weakness
              │
              ▼
    judge_pair(position, roast_bobby, roast_garry)
              │
              ├─→ judge(A=bobby, B=garry)
              ├─→ judge(A=garry, B=bobby)
              │
              ├─→ agree  → that strategy wins
              └─→ disagree → magnus (tie)
              │
              ▼
        tally updated, printed to stdout
```

The judge is a single Gemini call per order, run twice with the roasts swapped to cancel out position bias. If the longer roast is more than 1.4x the length of the shorter one, it gets truncated before judging so length alone can't decide the winner. Ties (`magnus`) are a normal, expected outcome, not an error case — it fires whenever the swapped judgments disagree or the judge itself calls it close.

---

## Running the arena

```bash
python main.py --rounds 8
```

Each round prints the position's theme, the winner, and a short excerpt of the judge's reasoning:

```text
hanging_queen: winner=garry | The queen on h4 is undefended and about to be...
back_rank_mate: winner=bobby | Sharper and funnier, correctly calls out the...
hopeless_endgame: winner=magnus | Both roasts are equally savage here...

strategy    wins    win_rate
bobby       3       37.5
garry       4       50.0
magnus      1       12.5
```

Position pool lives in `positions.py` — nine hardcoded FENs covering scholar's mate, fool's mate, a hanging queen, back rank mate, a hopeless king-and-pawn endgame, a smothered mate, a trapped queen, a pawn storm gone wrong, and the Opera Game finish. `--rounds` above the pool size samples with repeats.

---

## Caching

Every roast is cached under `.cache/` keyed by `sha256(fen | strategy | model_name)`. Re-running the same position with the same strategy and model is a disk read, not an API call — useful given Gemini's free-tier rate limits, which `client.py` also backs off on with a 12s sleep on 429s, up to 5 attempts.

---

## Checks

```bash
python checks.py
```

Five plain assertion checks, no pytest, run against a faked `_call_model` so nothing hits the network:

```text
[PASS] cache hit avoids a second model call
[PASS] judge_pair winner is always bobby/garry/magnus
[PASS] clear-cut roast wins regardless of argument order
[PASS] all positions have a plausible FEN shape
[PASS] run_arena(num_rounds=3) tally sums to 3
5/5 passed
```

---

## Project structure

```text
chess-roast-arena/
├── config.py
├── positions.py
├── client.py
├── prompts.py
├── judge.py
├── cache.py
├── arena.py
├── main.py
└── checks.py
```

---

## Limitations

- Position pool is fixed and hardcoded — nine FENs, no external dataset.
- Cache never invalidates or expires; delete `.cache/` manually to force fresh generations.
- Judge swap disagreement is treated as a tie, not investigated further — it's a signal, not a diagnosis of exactly which bias caused it.
- Single provider (Gemini) with a naive fixed-delay retry on rate limits, not exponential backoff.
- This is a toy built to practice prompt decomposition, pairwise LLM-as-judge, and caching, not a production eval harness.