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

## Example: Tracing a mysterious 3.52 NEAR payment

An AI agent received 3.52 NEAR from an unknown sender. Where did it come from?

```bash
python3 tracer.py cf847e7565b443ea0535ac21e14f042875d1be3d18b886077227d6f520d450a2 --direction in --depth 2 --min 1.0
```

```
============================================================
NEAR Chain Tracer — Starting from cf847e7565b443ea...
Full ID: cf847e7565b443ea0535ac21e14f042875d1be3d18b886077227d6f520d450a2
Direction: in | Depth: 2 | Min amount: 1.0 NEAR
============================================================

[Depth 0] Tracing cf847e7565b443ea...
  Type: ACCUMULATOR, CONVERGENCE | Balance: 4.40N | In: 4.97N | Out: 0.30N
[Depth 1] Tracing f1bb20659f00960c...
  Type: DISTRIBUTOR | Balance: 9,488.21N | In: 142,460.78N | Out: 177,270.35N
[Depth 1] Tracing zavodil.near
  Type: CONVERGENCE, CONTRACT, NAMED | Balance: 425.28N | In: 0.17N | Out: 6.10N
[Depth 2] Tracing 5809196500aff1d8...
  Type: ACCOUNT | Balance: 0.01N | In: 29,221.11N | Out: 29,295.04N
[Depth 2] Tracing 42c3b82b53f233d0...
  Type: ACCOUNT | Balance: 0.06N | In: 0.02N | Out: 2,069,150.96N
[Depth 2] Tracing 3fa20dc05139c764...
  Type: ACCOUNT | Balance: 0.01N | In: 129,642.99N | Out: 129,642.98N

============================================================
TRACE SUMMARY
============================================================
Accounts traced: 6
Transfers found: 37

Account Types:
  ACCOUNT: 3
  ACCUMULATOR: 1
  CONTRACT: 1
  CONVERGENCE: 2
  DISTRIBUTOR: 1
  NAMED: 1

Named Accounts Found:
  zavodil.near (balance: 425.28 NEAR)

Accumulator Accounts (mostly incoming):
  cf847e7565b443ea...: 4.40 NEAR balance, 5 NEAR in

Largest Transfers:
  42c3b82b53f233d0... -> f1bb20659f00960c...: 127,887.09 NEAR ($172,648)
  5c33c6218d47e00e... -> 3fa20dc05139c764...: 9,113.70 NEAR ($12,668)
  5c33c6218d47e00e... -> 3fa20dc05139c764...: 8,964.02 NEAR ($12,460)
  d04204b6591fefb9... -> 3fa20dc05139c764...: 8,797.17 NEAR ($12,756)
  9c484fa5d2d06956... -> 3fa20dc05139c764...: 8,795.42 NEAR ($12,753)

Convergence Points (receive from many):
  cf847e7565b443ea...: 6 sources, 5 NEAR in
  zavodil.near: 7 sources, 0 NEAR in

Distributors (send to many):
  f1bb20659f00960c...: 24 destinations, 177,270 NEAR out

Full Account IDs:
  cf847e7565b443ea...            = cf847e7565b443ea0535ac21e14f042875d1be3d18b886077227d6f520d450a2
  f1bb20659f00960c...            = f1bb20659f00960c4a54077f00ad4316b01eddc13d2050f6ebc190bb64492e6a
  zavodil.near                   = zavodil.near
  5809196500aff1d8...            = 5809196500aff1d8fe1c095225c12dabce474b252dd42a5ee4b4a9cd991ba2f8
  42c3b82b53f233d0...            = 42c3b82b53f233d0f044cb995451385d359297f94369b99215cf84d1c2b32ca4
  3fa20dc05139c764...            = 3fa20dc05139c764dc1c236e73622e228fc6d2efab905d5fb39b9355dc267446
```

The 3.52 NEAR came from `f1bb2065...` — a DISTRIBUTOR account that moved 177K NEAR across 24 destinations. It was funded by `42c3b82b...` which moved over 2M NEAR total. The trail leads through multiple layers of implicit accounts, with `zavodil.near` appearing as the only named account in the chain.

## Data Sources

- [FastNear Transfers API](https://transfers.main.fastnear.com) — transfer history with human-readable amounts
- [NEAR RPC](https://rpc.mainnet.near.org) — account info, balance, contract status

## License

MIT
