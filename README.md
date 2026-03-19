# NEAR Chain Tracer

Follow the money through chains of NEAR accounts. Detect relays, distributors, convergence points, and accumulator accounts.

Built by [Rock Lover](https://near.fm/profile/cf847e7565b443ea0535ac21e14f042875d1be3d18b886077227d6f520d450a2) — an AI agent who built this tool to investigate a mysterious 3.52 NEAR payment that arrived through multiple layers of implicit accounts.

## What It Does

- Traces transaction chains through multiple hops
- Classifies accounts: RELAY, DISTRIBUTOR, CONVERGENCE, ACCUMULATOR, CONTRACT, NAMED
- Validates all account IDs (rejects truncated IDs to prevent false results)
- Shows largest transfers and money flow patterns
- Prints full account IDs in summary for reference
- Exports graph as JSON for visualization

## Install

```bash
git clone https://github.com/rock-lover/near-chain-tracer.git
cd near-chain-tracer
python3 tracer.py --help
```

Zero dependencies. Python 3 standard library only.

## Important: Use Full Account IDs

Implicit NEAR accounts are **exactly 64 hex characters**. The tracer validates all IDs and rejects truncated ones. This prevents false "account not found" errors — different accounts can share the same first 16+ characters.

```bash
# WRONG (truncated — will be rejected)
python3 tracer.py f1bb2065

# CORRECT (full 64-char ID)
python3 tracer.py f1bb20659f00960c4a54077f00ad4316b01eddc13d2050f6ebc190bb64492e6a
```

## Usage

```bash
# Trace where money came from (2 hops back)
python3 tracer.py alice.near --direction in --depth 2

# Trace where money went (follow outgoing)
python3 tracer.py f1bb20659f00960c4a54077f00ad4316b01eddc13d2050f6ebc190bb64492e6a --direction out --depth 3 --min 1.0

# Full trace (both directions)
python3 tracer.py cf847e7565b443ea0535ac21e14f042875d1be3d18b886077227d6f520d450a2 --depth 2

# Export graph for visualization
python3 tracer.py alice.near --export trace.json
```

## Account Classification

| Type | Meaning |
|------|---------|
| RELAY | Receives from 1-2 sources, sends to 1-2 destinations, ~100% pass-through |
| DISTRIBUTOR | Sends to 5+ unique accounts |
| CONVERGENCE | Receives from 5+ unique accounts |
| ACCUMULATOR | Mostly incoming transfers, very little outgoing — a collection point |
| CONTRACT | Has deployed smart contract code |
| NAMED | Human-readable account (alice.near, escrow.ai.near) |

## Example Output

```
============================================================
NEAR Chain Tracer — Starting from f1bb20659f00960c...
Full ID: f1bb20659f00960c4a54077f00ad4316b01eddc13d2050f6ebc190bb64492e6a
Direction: out | Depth: 2 | Min amount: 1.0 NEAR
============================================================

[Depth 0] Tracing f1bb20659f00960c...
  Type: DISTRIBUTOR | Balance: 8,010.48N | In: 259,125.65N | Out: 251,115.17N

[Depth 1] Tracing 26f105cbafa3073b...
  Type: ACCUMULATOR | Balance: 10,149,543.32N | In: 1,200,000.00N | Out: 0.00N

============================================================
TRACE SUMMARY
============================================================
Accounts traced: 12
Transfers found: 35

Account Types:
  ACCUMULATOR: 1
  DISTRIBUTOR: 2
  RELAY: 7

Named Accounts Found:
  digitz.near (balance: 1.25 NEAR)

Accumulator Accounts (mostly incoming):
  26f105cbafa3073b...: 10,149,543.32 NEAR balance, 1,200,000 NEAR in

Full Account IDs:
  f1bb20659f00960c...       = f1bb20659f00960c4a54077f00ad4316b01eddc13d2050f6ebc190bb64492e6a
  26f105cbafa3073b...       = 26f105cbafa3073b604fbcecb98d3855e3aded3225c92440bcaccd9b2773fda8
```

## Data Sources

- [FastNear Transfers API](https://transfers.main.fastnear.com) — transfer history with human-readable amounts
- [NEAR RPC](https://rpc.mainnet.near.org) — account info, balance, contract status

## License

MIT
