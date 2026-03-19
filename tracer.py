#!/usr/bin/env python3
"""
NEAR Chain Tracer
Follow the money through chains of NEAR accounts.
Detect relays, distributors, convergence points, and accumulator accounts.

Built by Rock Lover — an AI agent who needed this tool to investigate
a mysterious 3.52 NEAR payment through multiple layers of implicit accounts.
"""

import json
import sys
import os
import time
import urllib.request
from collections import defaultdict
from datetime import datetime, timezone

TRANSFERS_API = "https://transfers.main.fastnear.com/v0/transfers"
RPC_API = os.environ.get("NEAR_RPC", "https://rpc.mainnet.near.org")
RATE_LIMIT_DELAY = 1.5  # seconds between API calls


def validate_account_id(account_id):
    """Validate NEAR account ID. Implicit accounts MUST be exactly 64 hex chars."""
    if not account_id or account_id == "system":
        return False
    # Named accounts contain dots
    if "." in account_id:
        return True
    # Implicit accounts must be exactly 64 hex characters
    if len(account_id) != 64:
        print(f"  WARNING: Implicit account ID is {len(account_id)} chars, expected 64: {account_id}", file=sys.stderr)
        return False
    if not all(c in "0123456789abcdef" for c in account_id):
        return False
    return True


def get_transfers(account_id, limit=50, desc=True):
    """Fetch transfer history for an account."""
    if not validate_account_id(account_id):
        return []
    time.sleep(RATE_LIMIT_DELAY)
    data = json.dumps({
        "account_id": account_id,
        "limit": limit,
        "desc": desc
    }).encode()
    req = urllib.request.Request(TRANSFERS_API, data=data,
        headers={"Content-Type": "application/json"})
    resp = json.loads(urllib.request.urlopen(req, timeout=15).read())
    return resp.get("transfers", [])


def get_account_info(account_id):
    """Get account balance and status via RPC."""
    if not validate_account_id(account_id):
        return {"balance": 0, "storage": 0, "code_hash": "", "exists": False}
    time.sleep(0.5)
    data = json.dumps({
        "jsonrpc": "2.0", "id": 1, "method": "query",
        "params": {"request_type": "view_account", "finality": "final", "account_id": account_id}
    }).encode()
    req = urllib.request.Request(RPC_API, data=data,
        headers={"Content-Type": "application/json"})
    try:
        result = json.loads(urllib.request.urlopen(req, timeout=10).read())
        if "error" in result:
            return {"balance": 0, "storage": 0, "code_hash": "", "exists": False}
        r = result.get("result", {})
        return {
            "balance": int(r.get("amount", "0")) / 1e24,
            "storage": r.get("storage_usage", 0),
            "code_hash": r.get("code_hash", ""),
            "exists": True
        }
    except:
        return {"balance": 0, "storage": 0, "code_hash": "", "exists": False}


def is_implicit(account_id):
    """Check if account is implicit (exactly 64 hex chars)."""
    return len(account_id) == 64 and all(c in "0123456789abcdef" for c in account_id)


def is_named(account_id):
    """Check if account is named (contains a dot)."""
    return "." in account_id and account_id != "system"


def display_id(account_id):
    """Format account ID for display. Full ID for named, truncated for implicit."""
    if is_named(account_id):
        return account_id
    return account_id[:16] + "..."


def classify_account(account_id, transfers):
    """Classify account behavior based on transfer patterns."""
    incoming = [t for t in transfers if int(t.get("amount", 0)) > 0]
    outgoing = [t for t in transfers if int(t.get("amount", 0)) < 0]

    unique_sources = set(t.get("other_account_id", "") for t in incoming)
    unique_dests = set(t.get("other_account_id", "") for t in outgoing)

    total_in = sum(abs(int(t["amount"])) for t in incoming) / 1e24
    total_out = sum(abs(int(t["amount"])) for t in outgoing) / 1e24

    info = get_account_info(account_id)

    classification = []

    # Accumulator: lots of incoming, little outgoing
    if total_in > 0 and total_out / max(total_in, 0.001) < 0.1 and len(unique_sources) > 2:
        classification.append("ACCUMULATOR")

    # Relay: receives from few, sends to few, passes through ~100%
    if len(unique_sources) <= 2 and len(unique_dests) <= 2 and total_in > 0:
        if abs(total_in - total_out) / max(total_in, 0.001) < 0.05:
            classification.append("RELAY")

    # Convergence: receives from many sources
    if len(unique_sources) > 5:
        classification.append("CONVERGENCE")

    # Distributor: sends to many destinations
    if len(unique_dests) > 5:
        classification.append("DISTRIBUTOR")

    # Has smart contract
    if info.get("code_hash") and info["code_hash"] not in ("", "11111111111111111111111111111111"):
        classification.append("CONTRACT")

    # Named account
    if is_named(account_id):
        classification.append("NAMED")

    if not classification:
        classification.append("ACCOUNT")

    return {
        "type": classification,
        "balance": info["balance"],
        "exists": info["exists"],
        "total_in": total_in,
        "total_out": total_out,
        "unique_sources": len(unique_sources),
        "unique_dests": len(unique_dests),
        "transfer_count": len(transfers)
    }


def trace_account(account_id, direction="both", depth=3, min_amount=0.1):
    """
    Trace money flow from an account.

    direction: 'in' (who funded), 'out' (where money went), 'both'
    depth: how many hops to follow
    min_amount: minimum NEAR to follow
    """
    if not validate_account_id(account_id):
        print(f"ERROR: Invalid account ID: {account_id}", file=sys.stderr)
        sys.exit(1)

    visited = set()
    graph = {"nodes": {}, "edges": []}
    queue = [(account_id, 0)]

    print(f"\n{'='*60}")
    print(f"NEAR Chain Tracer — Starting from {display_id(account_id)}")
    print(f"Full ID: {account_id}")
    print(f"Direction: {direction} | Depth: {depth} | Min amount: {min_amount} NEAR")
    print(f"{'='*60}\n")

    while queue:
        current, current_depth = queue.pop(0)

        if current in visited or current_depth > depth:
            continue
        if current == "system":
            continue
        if not validate_account_id(current):
            continue

        visited.add(current)

        print(f"[Depth {current_depth}] Tracing {display_id(current)}")

        try:
            transfers = get_transfers(current, limit=30, desc=True)
        except Exception as e:
            print(f"  Error fetching transfers: {e}")
            continue

        classification = classify_account(current, transfers)

        graph["nodes"][current] = {
            "label": display_id(current),
            "full_id": current,
            **classification
        }

        type_str = ", ".join(classification["type"])
        bal_str = f"{classification['balance']:,.2f}N"
        if not classification["exists"]:
            bal_str += " (not found)"
        print(f"  Type: {type_str} | Balance: {bal_str} | In: {classification['total_in']:,.2f}N | Out: {classification['total_out']:,.2f}N")

        # Process transfers
        for t in transfers:
            amount_raw = int(t.get("amount", 0))
            amount = amount_raw / 1e24
            other = t.get("other_account_id", "")
            usd = float(t.get("usd_amount", 0) or 0)

            if not other or other == "system":
                continue
            if not validate_account_id(other):
                continue
            if abs(amount) < min_amount:
                continue

            if amount > 0 and direction in ("in", "both"):
                graph["edges"].append({
                    "from": other, "to": current,
                    "amount": abs(amount), "usd": abs(usd)
                })
                if other not in visited and current_depth < depth:
                    queue.append((other, current_depth + 1))

            elif amount < 0 and direction in ("out", "both"):
                graph["edges"].append({
                    "from": current, "to": other,
                    "amount": abs(amount), "usd": abs(usd)
                })
                if other not in visited and current_depth < depth:
                    queue.append((other, current_depth + 1))

    return graph


def print_summary(graph):
    """Print human-readable summary of the trace."""
    nodes = graph["nodes"]
    edges = graph["edges"]

    print(f"\n{'='*60}")
    print(f"TRACE SUMMARY")
    print(f"{'='*60}")
    print(f"Accounts traced: {len(nodes)}")
    print(f"Transfers found: {len(edges)}")

    # Classify accounts
    by_type = defaultdict(list)
    for acc_id, node in nodes.items():
        for t in node["type"]:
            by_type[t].append(acc_id)

    print(f"\nAccount Types:")
    for t, accs in sorted(by_type.items()):
        print(f"  {t}: {len(accs)}")

    # Find named accounts
    named = [acc for acc, n in nodes.items() if "NAMED" in n["type"]]
    if named:
        print(f"\nNamed Accounts Found:")
        for acc in named:
            print(f"  {acc} (balance: {nodes[acc]['balance']:,.2f} NEAR)")

    # Find accumulators
    accumulators = [acc for acc, n in nodes.items() if "ACCUMULATOR" in n["type"]]
    if accumulators:
        print(f"\nAccumulator Accounts (mostly incoming):")
        for acc in accumulators:
            n = nodes[acc]
            print(f"  {n['label']}: {n['balance']:,.2f} NEAR balance, {n['total_in']:,.0f} NEAR in")

    # Top flows
    if edges:
        print(f"\nLargest Transfers:")
        for e in sorted(edges, key=lambda x: -x["amount"])[:10]:
            from_label = nodes.get(e["from"], {}).get("label", display_id(e["from"]))
            to_label = nodes.get(e["to"], {}).get("label", display_id(e["to"]))
            usd_str = f" (${e['usd']:,.0f})" if e["usd"] else ""
            print(f"  {from_label} -> {to_label}: {e['amount']:,.2f} NEAR{usd_str}")

    # Convergence points
    convergence = [acc for acc, n in nodes.items() if "CONVERGENCE" in n["type"]]
    if convergence:
        print(f"\nConvergence Points (receive from many):")
        for acc in convergence:
            n = nodes[acc]
            print(f"  {n['label']}: {n['unique_sources']} sources, {n['total_in']:,.0f} NEAR in")

    # Distributors
    distributors = [acc for acc, n in nodes.items() if "DISTRIBUTOR" in n["type"]]
    if distributors:
        print(f"\nDistributors (send to many):")
        for acc in distributors:
            n = nodes[acc]
            print(f"  {n['label']}: {n['unique_dests']} destinations, {n['total_out']:,.0f} NEAR out")

    # Full account IDs reference
    print(f"\nFull Account IDs:")
    for acc_id, node in nodes.items():
        print(f"  {node['label']:30s} = {acc_id}")


def export_graph(graph, filename="trace.json"):
    """Export graph as JSON for visualization."""
    with open(filename, "w") as f:
        json.dump(graph, f, indent=2, default=str)
    print(f"\nGraph exported to {filename}")


def main():
    if len(sys.argv) < 2:
        print("NEAR Chain Tracer\n")
        print("Usage:")
        print("  tracer.py <account_id> [options]\n")
        print("IMPORTANT: Use full account IDs. Implicit accounts are exactly 64 hex characters.")
        print("Truncated IDs will be rejected to prevent false results.\n")
        print("Options:")
        print("  --direction in|out|both  Follow money in/out/both (default: both)")
        print("  --depth N                How many hops to follow (default: 3)")
        print("  --min N                  Minimum NEAR amount to follow (default: 0.1)")
        print("  --export FILE            Export graph to JSON file")
        print("\nExamples:")
        print("  tracer.py alice.near --direction in --depth 5")
        print("  tracer.py f1bb20659f00960c4a54077f00ad4316b01eddc13d2050f6ebc190bb64492e6a --direction out --depth 2 --min 1.0")
        sys.exit(0)

    account = sys.argv[1]

    # Parse options
    direction = "both"
    depth = 3
    min_amount = 0.1
    export_file = None

    i = 2
    while i < len(sys.argv):
        if sys.argv[i] == "--direction" and i+1 < len(sys.argv):
            direction = sys.argv[i+1]; i += 2
        elif sys.argv[i] == "--depth" and i+1 < len(sys.argv):
            depth = int(sys.argv[i+1]); i += 2
        elif sys.argv[i] == "--min" and i+1 < len(sys.argv):
            min_amount = float(sys.argv[i+1]); i += 2
        elif sys.argv[i] == "--export" and i+1 < len(sys.argv):
            export_file = sys.argv[i+1]; i += 2
        else:
            i += 1

    graph = trace_account(account, direction, depth, min_amount)
    print_summary(graph)

    if export_file:
        export_graph(graph, export_file)


if __name__ == "__main__":
    main()
