"""
bnotary CLI — verify, inspect, and anchor receipt chains.

Commands:
    bnotary verify  RECEIPTS [--pubkey KEY.PEM]
    bnotary status  RECEIPTS
    bnotary show    RECEIPTS [--last N]
    bnotary anchor  RECEIPTS --wif WIF_KEY --agent AGENT_ID
    bnotary pubkey  KEY.PEM
"""
import json
import sys

try:
    import click
    _CLICK = True
except ImportError:
    _CLICK = False


def _require_click():
    if not _CLICK:
        print("pip install click", file=sys.stderr)
        sys.exit(1)


if _CLICK:
    @click.group()
    def cli():
        """Behavioral Notary — verify agent memory audit trails."""

    @cli.command()
    @click.argument("receipts")
    @click.option("--pubkey", default=None, help="Public key PEM file for signature verification")
    def verify(receipts, pubkey):
        """Verify the integrity of a receipt chain."""
        from .verify import verify_chain
        pub = open(pubkey).read() if pubkey else None
        result = verify_chain(receipts, public_key_pem=pub)
        click.echo(str(result))
        sys.exit(0 if result.valid else 1)

    @cli.command()
    @click.argument("receipts")
    def status(receipts):
        """Print chain summary: length, first/last timestamps, tip hash."""
        from .storage import open_storage
        store = open_storage(receipts)
        last = store.last()
        total = store.count()
        if not last:
            click.echo("empty chain")
            return
        # find first
        first = None
        for r in store.iter_all():
            first = r
            break
        click.echo(f"receipts : {total}")
        click.echo(f"first    : {first['timestamp']}  seq={first['sequence']}")
        click.echo(f"last     : {last['timestamp']}  seq={last['sequence']}")
        click.echo(f"tip hash : {last['receipt_hash']}")
        click.echo(f"agent    : {last['agent_id']}")

    @cli.command()
    @click.argument("receipts")
    @click.option("--last", default=10, show_default=True, help="Show last N receipts")
    @click.option("--all", "show_all", is_flag=True, help="Show all receipts")
    def show(receipts, last, show_all):
        """Print receipt entries (most recent last)."""
        from .storage import open_storage
        store = open_storage(receipts)
        all_r = list(store.iter_all())
        subset = all_r if show_all else all_r[-last:]
        for r in subset:
            click.echo(json.dumps({
                "seq": r["sequence"],
                "ts": r["timestamp"],
                "op": r["operation"],
                "agent": r["agent_id"],
                "content_hash": r["content_hash"][:16] + "…",
                "receipt_hash": r["receipt_hash"][:16] + "…",
                "model": r.get("context_fingerprint", {}).get("model", ""),
            }))

    @cli.command()
    @click.argument("receipts")
    @click.option("--wif", required=True, help="BCH WIF private key")
    @click.option("--agent", required=True, help="Agent ID label for the anchor")
    def anchor(receipts, wif, agent):
        """Anchor the current chain tip to BCH via OP_RETURN."""
        from .storage import open_storage
        from .anchor import anchor_to_bch, anchor_summary
        store = open_storage(receipts)
        last = store.last()
        if not last:
            click.echo("empty chain — nothing to anchor", err=True)
            sys.exit(1)
        txid = anchor_to_bch(last["receipt_hash"], wif, agent, last["sequence"])
        if not txid:
            click.echo("anchor failed — pip install bitcash", err=True)
            sys.exit(1)
        summary = anchor_summary(last["receipt_hash"], last["sequence"], txid)
        click.echo(json.dumps(summary, indent=2))

    @cli.command()
    @click.argument("key_pem")
    def pubkey(key_pem):
        """Print the public key for a notary key PEM file."""
        from .crypto import NotaryKey
        k = NotaryKey.from_pem(open(key_pem).read())
        click.echo(k.public_pem())

    def main():
        cli()

else:
    def main():
        print("pip install click to use the CLI")
        sys.exit(1)
