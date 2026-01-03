# Agent with Tools (Calculator + Search)

This repository contains a single-file example agent: `main.py`.

**What it does**
- Implements two tools: a safe `Calculator` and a simulated `Search`.
- Agent selects the appropriate tool based on user input.
- If a tool fails (error, timeout, or low-confidence/short result) the agent falls back to a simulated LLM and logs the route.

**Files**
- [main.py](main.py)

**Run**

Generic:

```bash
python main.py
```

Exact (Windows example used during development):

```powershell
& C:/Users/samka/AppData/Local/Python/pythoncore-3.14-64/python.exe main.py
```

**Examples / Tests**
- Math (uses Calculator):
  - Input: `What is sqrt(144) + 5?` → Route: `Calculator` → Answer: `17.0`
- Simulated search failure (tool error) → fallback to LLM:
  - Input: `search 404 test` → Route: `Fallback (LLM)` → Answer: simulated LLM response
- Direct LLM answer:
  - Input: `Who are you?` → Route: `Direct LLM` → Answer: `I am an AI assistant (simulated LLM).`
- Search with confident result:
  - Input: `search Tell me something about Tunisia` → Route: `Search` → Answer: search summary
- Search returning a short result (low confidence) → fallback to LLM:
  - Input: `search short summary` → Route: `Fallback (LLM)`

**How to simulate behaviors**
- Force a search error by including `404` or the token `simulate_error` in the query (e.g., `search simulate_error something`).
- Force a low-confidence search result by including the word `short` in the query (e.g., `search short summary`).

**Notes**
- The `Calculator` uses a safe AST evaluator and a restricted `eval` fallback to support common math functions like `sqrt()`.
- The `llm_fallback()` is simulated; replace it with real LLM calls if desired.

If you want, I can:
- Commit the change,
- Add `pytest` unit tests for the scenarios, or
- Extend the README with contribution and development instructions.
