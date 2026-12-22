# System Design Part 1 - Polling, WebSockets, Pub/Sub, Webhooks, SQL vs NoSQL

By Aventure Cloud

Seat B12 availability for NorthHarvest Tickets via polling vs push, pub/sub fan-out across two servers, signed webhooks, and a SQL-vs-NoSQL store choice helper.

Fictional data only: NorthHarvest Tickets, seat B12, example domains/IPs.
Offline, standard-library-only Python. No API keys, no cloud resources,
nothing deployed. This is a teaching simulation, not production code.

Companion: System Design Part 2 covers related building blocks from a
general platform angle; this lab stays specific to the concert ticket app.

## Run

```bash
PYTHONPATH=src python3 -m websockets_data   # demo
python3 eval_gate.py              # eval gate (bypass + reject cases)
python3 -m pytest -q              # 12 tests
```

## Demo output (real run)

```text
poll before sale: available requests: 1
sold on server-1, pushed to: ['server-1', 'server-2']
push received server-2: [('fan-on-server-2', {'seat': 'B12', 'status': 'sold', 'version': 1})]
poll after sale: sold:fan-9 requests: 2
webhook: {'delivered': True, 'attempts': 1}
orders store: {'choice': 'SQL', 'reason': 'joins/transactions (orders + seats + payments must agree)'}
clickstream store: {'choice': 'NoSQL', 'reason': 'flexible schema / key-value access at high write volume'}
```

## Eval gate output (real run)

```text
PASS seat B12 double-sell rejected
PASS unauthorized pub/sub subscriber rejected
PASS forged webhook signature rejected
EVAL GATE: PASS
```

## Key ideas

- Polling is simple but stale between polls and wastes requests.
- Push delivers seat changes immediately; with many servers a shared pub/sub broker fans events across them.
- Webhooks are server-to-server callbacks; sign them and retry with a cap.
- SQL fits orders/seats/payments that must agree; NoSQL fits flexible key-value data at volume.

## Honest limits

- Simulation only: in-memory state, no network, no database, no deployment.
- Numbers come from the deterministic demo/tests above, not benchmarks.
- 12 self-written regression tests covering the behaviours in
  `tests/test_core.py` and the reject cases in `eval_gate.py`.

## Layout

- `src/websockets_data/core.py` - implementation
- `src/websockets_data/__main__.py` - demo (`python -m websockets_data`)
- `tests/test_core.py` - pytest suite
- `eval_gate.py` - gate script, exits non-zero on any failed check
- `knowledge/notes.md` - study notes
