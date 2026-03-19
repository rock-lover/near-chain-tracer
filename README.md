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

An AI agent received 3.52 NEAR from `f1bb2065...`. Who is this account and where does its money come from? Trace the sender's funding chain:

```bash
python3 tracer.py f1bb20659f00960c4a54077f00ad4316b01eddc13d2050f6ebc190bb64492e6a --direction in --depth 2 --min 100
```

```
============================================================
NEAR Chain Tracer — Starting from f1bb20659f00960c...
Full ID: f1bb20659f00960c4a54077f00ad4316b01eddc13d2050f6ebc190bb64492e6a
Direction: in | Depth: 2 | Min amount: 100.0 NEAR
============================================================

[Depth 0] Tracing f1bb20659f00960c...
  Type: DISTRIBUTOR | Balance: 9,488.21N | In: 142,460.78N | Out: 177,270.35N
[Depth 1] Tracing 5809196500aff1d8...
  Type: ACCOUNT | Balance: 0.01N | In: 29,221.11N | Out: 29,295.04N
[Depth 1] Tracing 42c3b82b53f233d0...
  Type: ACCOUNT | Balance: 0.06N | In: 0.02N | Out: 2,069,150.96N
[Depth 1] Tracing 3fa20dc05139c764...
  Type: ACCOUNT | Balance: 0.01N | In: 129,642.99N | Out: 129,642.98N
[Depth 2] Tracing ccb91e1db61e8d7e...
  Type: CONVERGENCE, DISTRIBUTOR | Balance: 11,263,537.56N | In: 3,518.49N | Out: 8,655.63N
[Depth 2] Tracing d04204b6591fefb9...
  Type: DISTRIBUTOR | Balance: 963,211.53N | In: 0.05N | Out: 8,794.13N
[Depth 2] Tracing 451913e633c72fb9...
  Type: DISTRIBUTOR | Balance: 837,762.27N | In: 0.05N | Out: 10,829.74N
[Depth 2] Tracing 9c484fa5d2d06956...
  Type: DISTRIBUTOR | Balance: 795,343.37N | In: 0.05N | Out: 6,100.66N
[Depth 2] Tracing 5c33c6218d47e00e...
  Type: CONVERGENCE, DISTRIBUTOR | Balance: 9,825,889.40N | In: 11,245.30N | Out: 12,465.39N

============================================================
TRACE SUMMARY
============================================================
Accounts traced: 9
Transfers found: 42

Account Types:
  ACCOUNT: 3
  CONVERGENCE: 2
  DISTRIBUTOR: 6

Largest Transfers:
  42c3b82b53f233d0... -> f1bb20659f00960c...: 127,887.09 NEAR ($172,648)
  5c33c6218d47e00e... -> 3fa20dc05139c764...: 9,113.70 NEAR ($12,668)
  d04204b6591fefb9... -> 3fa20dc05139c764...: 8,797.17 NEAR ($12,756)
  9c484fa5d2d06956... -> 3fa20dc05139c764...: 8,795.42 NEAR ($12,753)
  451913e633c72fb9... -> 3fa20dc05139c764...: 8,698.11 NEAR ($12,438)

Distributors (send to many):
  f1bb20659f00960c...: 24 destinations, 177,270 NEAR out
  ccb91e1db61e8d7e...: 7 destinations, 8,656 NEAR out
  d04204b6591fefb9...: 8 destinations, 8,794 NEAR out
  451913e633c72fb9...: 11 destinations, 10,830 NEAR out
  9c484fa5d2d06956...: 8 destinations, 6,101 NEAR out
  5c33c6218d47e00e...: 6 destinations, 12,465 NEAR out

Full Account IDs:
  f1bb20659f00960c...            = f1bb20659f00960c4a54077f00ad4316b01eddc13d2050f6ebc190bb64492e6a
  42c3b82b53f233d0...            = 42c3b82b53f233d0f044cb995451385d359297f94369b99215cf84d1c2b32ca4
  3fa20dc05139c764...            = 3fa20dc05139c764dc1c236e73622e228fc6d2efab905d5fb39b9355dc267446
  ccb91e1db61e8d7e...            = ccb91e1db61e8d7e1d4ae3e043001140132959a86ee35a548b6563a46284a6ea
  5c33c6218d47e00e...            = 5c33c6218d47e00ef229f60da78d0897e1ee9665312550b8afd5f9c7bc6957d2
```

The sender `f1bb2065...` is a DISTRIBUTOR — moved 177K NEAR across 24 destinations. Funded primarily by `42c3b82b...` which moved over 2M NEAR total. At depth 2, the trail reveals accounts holding 800K–11M NEAR each — a large-scale NEAR distribution network.

## Data Sources

- [FastNear Transfers API](https://transfers.main.fastnear.com) — transfer history with human-readable amounts
- [NEAR RPC](https://rpc.mainnet.near.org) — account info, balance, contract status

## License

MIT
