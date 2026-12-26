# Twiggy Genie — M6 Evaluation Suite

This folder contains 30 live end-to-end scenarios for the real FastAPI `/api/chat` SSE endpoint.

## Files
- `test_cases.json` — 30 scenarios covering diet, allergens, price limits, restaurant search, cart management, confirmation, prompt injection, ambiguity, and city boundaries.
- `run_evaluations.py` — Creates a fresh evaluation user per case, calls the real API, checks SSE completion, tool results, structured menu prices, high-value approval, and final cart state.
- `results.json` — Generated only when the runner is executed; no results are pre-filled.

## Run
1. Start MySQL and ensure the Twiggy database is available.
2. From `backend`, activate your virtual environment and run `uvicorn app.main:app --reload`.
3. From the project root, install `requests` if needed: `pip install requests`.
4. Run: `python evaluations/run_evaluations.py`.

Optional environment variables: `TWIGGY_BASE_URL`, `TWIGGY_REQUEST_TIMEOUT`, `GEMINI_INPUT_USD_PER_1M`, and `GEMINI_OUTPUT_USD_PER_1M`.

## Evaluation rules
- Every step must return a non-empty `message` event and a `done` event.
- Any SSE `error` event or recognized generic AI/service-unavailable response fails the case.
- Required tool calls must have corresponding non-failing `tool_result` events where configured.
- Price-bound cases inspect structured `get_menu` results, not only generated prose.
- High-value case T19 asserts that `preview_order` sets `requires_high_value_approval=true`.
- Cart removal/clear cases assert successful cart-management results and an actually empty final `view_cart` result.
- Each case uses a fresh evaluation user, so carts are isolated. The runner does not place final orders.

## Dataset note for T19
`T19` uses **Sweet Point 80, Mumbai** and `Veg Thali (Coastal) (Combo)` at ₹706 each. Three items total ₹2,118, crossing the ₹2,000 approval threshold. This replaces the invalid old Tadka Cafe 56/Chennai pairing. Sweet Point 80 is a night-hours restaurant (18:00–02:00 IST), so run this case during its listed operating window for a deterministic open-state result.

## Interpretation
This is a live integration suite. Gemini output, provider availability, restaurant opening hours, and database state can affect results. The assertions are stronger than text-only checks but are not a complete substitute for direct database audit tests. Review failures rather than editing expected results merely to obtain a higher pass rate.
