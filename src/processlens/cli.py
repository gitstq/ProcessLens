#!/usr/bin/env python3
"""
ProcessLens CLI - Command Line Interface
"""

import sys
import argparse
import json
from typing import Optional
from .core import ProcessAnalyzer
from .monitor import ProcessMonitor
from .visualizer import Visualizer


def create_parser() -> argparse.ArgumentParser:
    """Create argument parser"""
    parser = argparse.ArgumentParser(
        prog="processlens",
        description="🔍 ProcessLens - Lightweight Process Intelligence Tracing & System Monitoring Engine",
        formatter_class=argparse.RawDescriptionHelpFormatter,
        epilog="""
Examples:
  processlens list                    # List all processes
  processlens info <PID>              # Show process details
  processlens tree                    # Show process tree
  processlens tree <PID>              # Show process tree from PID
  processlens why <PID>               # Analyze why process is running
  processlens stats                   # Show system statistics
  processlens find <name>             # Find processes by name
  processlens monitor <PID>           # Monitor a process
  processlens export tree --format mermaid  # Export tree as Mermaid diagram
        """
    )
    
    parser.add_argument(
        "--version",
        action="version",
        version="%(prog)s 1.0.0"
    )
    parser.add_argument(
        "--no-color",
        action="store_true",
        help="Disable colored output"
    )
    parser.add_argument(
        "--json",
        action="store_true",
        help="Output as JSON"
    )
    
    subparsers = parser.add_subparsers(dest="command", help="Commands")
    
    # list command
    list_parser = subparsers.add_parser("list", help="List running processes")
    list_parser.add_argument("-n", "--limit", type=int, default=20, help="Limit number of results")
    list_parser.add_argument("-s", "--sort", choices=["memory", "cpu", "pid", "name"], default="memory", help="Sort by")
    
    # info command
    info_parser = subparsers.add_parser("info", help="Show process details")
    info_parser.add_argument("pid", type=int, help="Process ID")
    
    # tree command
    tree_parser = subparsers.add_parser("tree", help="Show process tree")
    tree_parser.add_argument("pid", type=int, nargs="?", help="Root process ID (default: all)")
    tree_parser.add_argument("-d", "--details", action="store_true", help="Show detailed info")
    
    # why command
    why_parser = subparsers.add_parser("why", help="Analyze why process is running")
    why_parser.add_argument("pid", type=int, help="Process ID")
    
    # stats command
    stats_parser = subparsers.add_parser("stats", help="Show system statistics")
    
    # find command
    find_parser = subparsers.add_parser("find", help="Find processes by name")
    find_parser.add_argument("name", help="Process name (partial match)")
    
    # monitor command
    monitor_parser = subparsers.add_parser("monitor", help="Monitor a process")
    monitor_parser.add_argument("pid", type=int, help="Process ID")
    monitor_parser.add_argument("-d", "--duration", type=float, default=60, help="Monitoring duration (seconds)")
    monitor_parser.add_argument("-i", "--interval", type=float, default=1, help="Update interval (seconds)")
    
    # export command
    export_parser = subparsers.add_parser("export", help="Export process data")
    export_subparsers = export_parser.add_subparsers(dest="export_type", help="Export type")
    
    tree_export = export_subparsers.add_parser("tree", help="Export process tree")
    tree_export.add_argument("pid", type=int, nargs="?", help="Root process ID")
    tree_export.add_argument("-f", "--format", choices=["mermaid", "json"], default="mermaid", help="Export format")
    
    return parser


def cmd_list(args, analyzer: ProcessAnalyzer, visualizer: Visualizer) -> int:
    """Handle list command"""
    processes = analyzer.list_processes()
    
    # Sort processes
    if args.sort == "memory":
        processes.sort(key=lambda p: p.memory_rss, reverse=True)
    elif args.sort == "cpu":
        processes.sort(key=lambda p: p.cpu_percent, reverse=True)
    elif args.sort == "pid":
        processes.sort(key=lambda p: p.pid)
    elif args.sort == "name":
        processes.sort(key=lambda p: p.name.lower())
    
    if args.json:
        data = [p.to_dict() for p in processes[:args.limit]]
        print(visualizer.json_output(data))
    else:
        print(visualizer.process_table(processes, args.limit))
    
    return 0


def cmd_info(args, analyzer: ProcessAnalyzer, visualizer: Visualizer) -> int:
    """Handle info command"""
    info = analyzer.get_process_info(args.pid)
    if not info:
        print(f"Error: Process {args.pid} not found", file=sys.stderr)
        return 1
    
    if args.json:
        print(visualizer.json_output(info.to_dict()))
    else:
        print(visualizer.process_details(info))
    
    return 0


def cmd_tree(args, analyzer: ProcessAnalyzer, visualizer: Visualizer) -> int:
    """Handle tree command"""
    nodes = analyzer.build_process_tree(args.pid)
    if not nodes:
        print(f"Error: No processes found", file=sys.stderr)
        return 1
    
    if args.json:
        data = [n.to_dict() for n in nodes]
        print(visualizer.json_output(data))
    else:
        print(visualizer.process_tree(nodes, args.details))
    
    return 0


def cmd_why(args, analyzer: ProcessAnalyzer, visualizer: Visualizer) -> int:
    """Handle why command"""
    analysis = analyzer.analyze_process_startup(args.pid)
    
    if "error" in analysis:
        print(f"Error: {analysis['error']}", file=sys.stderr)
        return 1
    
    if args.json:
        print(visualizer.json_output(analysis))
    else:
        print(visualizer.startup_analysis(analysis))
    
    return 0


def cmd_stats(args, analyzer: ProcessAnalyzer, visualizer: Visualizer) -> int:
    """Handle stats command"""
    stats = analyzer.get_system_stats()
    
    if args.json:
        # Convert ProcessInfo objects to dicts
        stats_dict = stats.copy()
        stats_dict["top_memory_processes"] = [p.to_dict() for p in stats["top_memory_processes"]]
        print(visualizer.json_output(stats_dict))
    else:
        print(visualizer.system_stats(stats))
    
    return 0


def cmd_find(args, analyzer: ProcessAnalyzer, visualizer: Visualizer) -> int:
    """Handle find command"""
    processes = analyzer.find_process_by_name(args.name)
    
    if not processes:
        print(f"No processes found matching '{args.name}'", file=sys.stderr)
        return 1
    
    if args.json:
        print(visualizer.json_output([p.to_dict() for p in processes]))
    else:
        print(f"Found {len(processes)} process(es) matching '{args.name}':\n")
        print(visualizer.process_table(processes, len(processes)))
    
    return 0


def cmd_monitor(args, analyzer: ProcessAnalyzer, visualizer: Visualizer) -> int:
    """Handle monitor command"""
    info = analyzer.get_process_info(args.pid)
    if not info:
        print(f"Error: Process {args.pid} not found", file=sys.stderr)
        return 1
    
    print(f"Monitoring process {args.pid} ({info.name}) for {args.duration}s...")
    print("Press Ctrl+C to stop\n")
    
    monitor = ProcessMonitor(analyzer)
    
    try:
        def print_snapshot(snapshot):
            p = snapshot.process
            print(f"\r[{snapshot.timestamp:.0f}] CPU: {p.cpu_percent:5.1f}% | MEM: {visualizer.format_bytes(p.memory_rss):>10} | Files: {p.open_files} | Conn: {p.connections}", end="", flush=True)
        
        monitor.watch_process(args.pid, print_snapshot, args.interval)
    except KeyboardInterrupt:
        print("\n\nMonitoring stopped.")
    
    return 0


def cmd_export(args, analyzer: ProcessAnalyzer, visualizer: Visualizer) -> int:
    """Handle export command"""
    if args.export_type == "tree":
        nodes = analyzer.build_process_tree(args.pid)
        if not nodes:
            print("Error: No processes found", file=sys.stderr)
            return 1
        
        if args.format == "mermaid":
            print(visualizer.process_tree_mermaid(nodes))
        else:
            print(visualizer.json_output([n.to_dict() for n in nodes]))
    
    return 0


def main(args: Optional[list] = None) -> int:
    """Main entry point"""
    parser = create_parser()
    args = parser.parse_args(args)
    
    if not args.command:
        parser.print_help()
        return 1
    
    # Initialize components
    analyzer = ProcessAnalyzer()
    visualizer = Visualizer(use_color=not args.no_color)
    
    # Route to command handler
    handlers = {
        "list": cmd_list,
        "info": cmd_info,
        "tree": cmd_tree,
        "why": cmd_why,
        "stats": cmd_stats,
        "find": cmd_find,
        "monitor": cmd_monitor,
        "export": cmd_export,
    }
    
    handler = handlers.get(args.command)
    if handler:
        return handler(args, analyzer, visualizer)
    else:
        parser.print_help()
        return 1


if __name__ == "__main__":
    sys.exit(main())
