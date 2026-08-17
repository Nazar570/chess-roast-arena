# Chess Roast Arena

A fun little sandbox where two AI prompting strategies trash-talk chess positions and a judge picks the winner. One strategy fires off a single savage roast in one shot, the other takes its time — first scouting the position for concrete weaknesses, then writing a roast that actually uses them. An LLM judge settles the beef by comparing both roasts twice with the order flipped, so nobody wins just because they went first or wrote more words.

---

## Stack

- **Language:** Python 3.11+
- **LLM provider:** Google Gemini (`gemini-2.5-flash` by default)
- **Local provider:** Ollama, switchable via `PROVIDER` in `.env`
- **Structured outputs:** Pydantic v2
- **Config:** pydantic-settings
- **Cache:** local disk, JSON per FEN/strategy/model key
- **CLI:** argparse

---

## Setup

```bash
git clone https://github.com/Nazar570/chess-roast-arena.git
cd chess-roast-arena

python3 -m venv .venv
source .venv/bin/activate

pip install pydantic pydantic-settings google-genai requests
```

Set your key:

```bash
export GEMINI_API_KEY="..."
```

Or drop it in a `.env` file — `config.py` reads it automatically. To run fully local instead, set `PROVIDER=ollama` and `ANSWER_MODEL=<your ollama model>` in `.env`, and make sure `ollama list` shows that model. Ollama is expected on `http://localhost:11434`.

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
        tally + streak updated, printed to stdout
```

The judge is a single call per order, run twice with the roasts swapped to cancel out position bias. If the longer roast is more than 1.4x the length of the shorter one, it gets truncated before judging so length alone can't decide the winner. Ties (`magnus`) are a normal, expected outcome, not an error case — it fires whenever the swapped judgments disagree or the judge itself calls it close.

On top of the tally, the arena tracks the longest run of consecutive wins by the same strategy across the session. Anything below two in a row is silent; two or more gets called out at the end as a hot streak.

---

## Running the arena

```bash
python main.py --rounds 8
```

Each round prints the position's theme, the winner, and a short excerpt of the judge's reasoning. If one strategy strings together wins, a streak line shows up at the end:

```text
hanging_queen: winner=garry | The queen on h4 is undefended and about to be...
back_rank_mate: winner=bobby | Sharper and funnier, correctly calls out the...
smothered_mate: winner=garry | References the exact knight-delivered mate net...
opera_game_mate: winner=garry | Roasts the exposed king with real precision...

hot streak: garry won 3 rounds in a row

strategy    wins    win_rate
bobby       3       37.5
garry       4       50.0
magnus      1       12.5
```

Position pool lives in `positions.py` — nine hardcoded FENs covering scholar's mate, fool's mate, a hanging queen, back rank mate, a hopeless king-and-pawn endgame, a smothered mate, a trapped queen, a pawn storm gone wrong, and the Opera Game finish. `--rounds` above the pool size samples with repeats.

---

## Caching

Every roast is cached under `.cache/` keyed by `sha256(fen | strategy | model_name)`. Re-running the same position with the same strategy and model is a disk read, not an API call — useful given Gemini's free-tier rate limits, which `client.py` also backs off on with a retry-with-delay loop on 429s. Switching `PROVIDER` gets its own cache namespace automatically, since the model name is part of the key — no manual cache clearing needed to go from Gemini roasts to Ollama roasts.

---

## Checks

```bash
python checks.py
```

Eight plain assertion checks, no pytest, run against a faked `_call_model` so nothing hits the network:

```text
[PASS] cache hit avoids a second model call
[PASS] judge_pair winner is always bobby/garry/magnus
[PASS] clear-cut roast wins regardless of argument order
[PASS] all positions have a plausible FEN shape
[PASS] run_arena(num_rounds=3) tally sums to 3
[PASS] provider setting dispatches to the correct call function
[PASS] markdown wrapped verdicts are parsed correctly
[PASS] longest streak helper finds the correct run
8/8 passed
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
- Ollama has no rate limits but is noticeably more position-biased as a judge — on local testing, tie rate jumped noticeably because the judge kept preferring whichever roast was in the second slot regardless of content, which the swap mechanism correctly caught and converted into ties instead of false wins.
- Streak tracking only counts strategy wins back to back; a tie in the middle of a run resets the count rather than pausing it.
- This is a toy built to practice prompt decomposition, pairwise LLM-as-judge, and caching, not a production eval harness.