"""MiMo Docs Copilot CLI.

Usage:
    mimo-docs scan ./my-project           # Scan and generate docs
    mimo-docs scan ./my-project -p mimo   # Use MiMo provider
    mimo-docs scan ./my-project -o ./out  # Custom output dir
    mimo-docs list-providers               # Show available providers
"""

from __future__ import annotations

import argparse
import asyncio
import sys
from pathlib import Path

from dotenv import load_dotenv
from rich.console import Console
from rich.panel import Panel
from rich.table import Table

from mimo_docs.models.provider import ProviderRegistry
from mimo_docs.orchestrator import Orchestrator
from mimo_docs.utils.config import load_config

console = Console()


def build_parser() -> argparse.ArgumentParser:
    parser = argparse.ArgumentParser(prog="mimo-docs", description="MiMo Docs Copilot — AI-Powered Legacy Code Documentation")
    sub = parser.add_subparsers(dest="command")

    scan_p = sub.add_parser("scan", help="Scan a codebase and generate documentation")
    scan_p.add_argument("target", help="Path to target codebase directory")
    scan_p.add_argument("-p", "--provider", default=None, help="Model provider")
    scan_p.add_argument("-o", "--output", default=None, help="Output directory")
    scan_p.add_argument("-c", "--config", default=None, help="Config file path")
    scan_p.add_argument("-v", "--verbose", action="store_true")

    sub.add_parser("list-providers", help="List available providers")
    sub.add_parser("version", help="Show version")
    return parser


def cmd_list_providers(config: dict) -> None:
    providers = config.get("providers", {})
    table = Table(title="Available Model Providers")
    table.add_column("Name", style="cyan")
    table.add_column("Type", style="green")
    table.add_column("Model", style="yellow")
    for name, cfg in providers.items():
        table.add_row(name, cfg.get("type", "?"), cfg.get("model", "?"))
    console.print(table)


async def cmd_scan(args: argparse.Namespace, config: dict) -> None:
    target = Path(args.target).resolve()
    if not target.is_dir():
        console.print(f"[red]Error:[/red] Not a directory: {args.target}")
        sys.exit(1)

    if args.provider:
        config["default_provider"] = args.provider
    if args.output:
        config.setdefault("output", {})["output_dir"] = args.output

    import logging
    level = logging.DEBUG if args.verbose else logging.INFO
    handler = logging.StreamHandler()
    handler.setFormatter(logging.Formatter("%(message)s"))
    logger = logging.getLogger("mimo_docs")
    logger.setLevel(level)
    logger.addHandler(handler)

    console.print(Panel.fit(
        f"[bold cyan]{target.name}[/bold cyan]\n"
        f"Provider: {config.get('default_provider', 'mimo')}\n"
        f"Path: {target}",
        title="MiMo Docs Copilot",
        border_style="cyan",
    ))

    registry = ProviderRegistry.from_config(config)
    orch = Orchestrator(registry=registry, config=config, logger=logger)

    console.print("\n[bold]Starting documentation pipeline...[/bold]\n")
    console.print("  Scanner → Analyzer → Generator → Validator")
    console.print("  " + "─" * 60)

    try:
        result = await orch.run(str(target))
    except Exception as exc:
        console.print(f"\n[red bold]Pipeline failed:[/red bold] {exc}")
        sys.exit(1)

    # Save output
    output_dir = Path(config.get("output", {}).get("output_dir", "./docs_output"))
    output_dir.mkdir(parents=True, exist_ok=True)

    for stage, content in result["stages"].items():
        outfile = output_dir / f"{stage}.md"
        with open(outfile, "w", encoding="utf-8") as f:
            f.write(content)

    stats = result["stats"]
    console.print("\n" + "─" * 60)
    console.print(Panel.fit(
        f"Files Scanned: [cyan]{stats['files_scanned']}[/cyan]\n"
        f"Total Tokens: [yellow]{stats['total_tokens']:,}[/yellow]\n"
        f"Stages: {stats['stages_completed']}/4 completed\n"
        f"Estimated Savings: [green]{stats['tokens_saved']}[/green]",
        title="Pipeline Complete",
        border_style="green",
    ))
    console.print(f"\n[dim]Documentation saved to: {output_dir.resolve()}[/dim]")


def main() -> None:
    load_dotenv()
    parser = build_parser()
    args = parser.parse_args()

    if args.command == "version":
        from mimo_docs import __version__
        console.print(f"MiMo Docs Copilot v{__version__}")
        return

    config = load_config(args.config if hasattr(args, "config") else None)

    if args.command == "list-providers":
        cmd_list_providers(config)
        return
    if args.command == "scan":
        asyncio.run(cmd_scan(args, config))
        return

    parser.print_help()


if __name__ == "__main__":
    main()
