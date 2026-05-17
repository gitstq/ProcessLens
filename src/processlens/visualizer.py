"""
Process visualization and output formatting
"""

import json
from typing import List, Dict, Any, Optional
from datetime import datetime
from .core import ProcessInfo, ProcessTreeNode


class Visualizer:
    """Output formatting and visualization"""
    
    # ANSI color codes
    COLORS = {
        "reset": "\033[0m",
        "bold": "\033[1m",
        "red": "\033[91m",
        "green": "\033[92m",
        "yellow": "\033[93m",
        "blue": "\033[94m",
        "magenta": "\033[95m",
        "cyan": "\033[96m",
        "white": "\033[97m",
        "gray": "\033[90m"
    }
    
    def __init__(self, use_color: bool = True):
        self.use_color = use_color
    
    def _color(self, text: str, color: str) -> str:
        """Apply color to text"""
        if not self.use_color:
            return text
        return f"{self.COLORS.get(color, '')}{text}{self.COLORS['reset']}"
    
    def format_bytes(self, bytes_val: int) -> str:
        """Format bytes to human readable"""
        for unit in ["B", "KB", "MB", "GB", "TB"]:
            if bytes_val < 1024:
                return f"{bytes_val:.1f} {unit}"
            bytes_val /= 1024
        return f"{bytes_val:.1f} PB"
    
    def format_duration(self, seconds: float) -> str:
        """Format duration to human readable"""
        if seconds < 60:
            return f"{int(seconds)}s"
        elif seconds < 3600:
            return f"{int(seconds / 60)}m"
        elif seconds < 86400:
            return f"{int(seconds / 3600)}h"
        else:
            return f"{int(seconds / 86400)}d"
    
    def process_table(self, processes: List[ProcessInfo], limit: int = 20) -> str:
        """Format process list as table"""
        if not processes:
            return "No processes found."
        
        # Sort by memory usage by default
        processes = sorted(processes, key=lambda p: p.memory_rss, reverse=True)[:limit]
        
        lines = []
        header = f"{'PID':<8} {'NAME':<20} {'USER':<12} {'MEM':<10} {'STATUS':<8} {'THREADS':<8} {'CMDLINE'}"
        lines.append(self._color(header, "bold"))
        lines.append("-" * 100)
        
        for p in processes:
            name = p.name[:19] if len(p.name) > 19 else p.name
            user = p.username[:11] if len(p.username) > 11 else p.username
            mem = self.format_bytes(p.memory_rss)
            cmdline = p.cmdline[:50] + "..." if len(p.cmdline) > 50 else p.cmdline
            
            # Color based on memory usage
            mem_color = "green"
            if p.memory_percent > 50:
                mem_color = "red"
            elif p.memory_percent > 20:
                mem_color = "yellow"
            
            line = f"{p.pid:<8} {name:<20} {user:<12} {self._color(mem, mem_color):<10} {p.status:<8} {p.threads:<8} {cmdline}"
            lines.append(line)
        
        return "\n".join(lines)
    
    def process_tree(self, nodes: List[ProcessTreeNode], show_details: bool = False) -> str:
        """Format process tree"""
        lines = []
        
        def render_node(node: ProcessTreeNode, prefix: str = "", is_last: bool = True):
            p = node.process
            connector = "└── " if is_last else "├── "
            
            name_color = "cyan" if p.pid == 1 else "white"
            name = self._color(p.name, name_color)
            
            if show_details:
                info = f"{name} (PID: {p.pid}, MEM: {self.format_bytes(p.memory_rss)}, USER: {p.username})"
            else:
                info = f"{name} ({p.pid})"
            
            lines.append(prefix + connector + info)
            
            new_prefix = prefix + ("    " if is_last else "│   ")
            children = node.children
            for i, child in enumerate(children):
                render_node(child, new_prefix, i == len(children) - 1)
        
        for i, node in enumerate(nodes):
            render_node(node, "", i == len(nodes) - 1)
        
        return "\n".join(lines)
    
    def process_tree_mermaid(self, nodes: List[ProcessTreeNode]) -> str:
        """Generate Mermaid diagram for process tree"""
        lines = ["graph TD"]
        node_ids = {}
        counter = [0]
        
        def get_node_id(pid: int) -> str:
            if pid not in node_ids:
                node_ids[pid] = f"P{counter[0]}"
                counter[0] += 1
            return node_ids[pid]
        
        def traverse(node: ProcessTreeNode):
            p = node.process
            node_id = get_node_id(p.pid)
            label = f"{p.name}\\nPID: {p.pid}"
            lines.append(f'    {node_id}["{label}"]')
            
            for child in node.children:
                child_id = get_node_id(child.process.pid)
                lines.append(f"    {node_id} --> {child_id}")
                traverse(child)
        
        for node in nodes:
            traverse(node)
        
        return "\n".join(lines)
    
    def process_details(self, info: ProcessInfo) -> str:
        """Format detailed process information"""
        lines = []
        lines.append(self._color("═" * 60, "blue"))
        lines.append(self._color(f"  Process Details: {info.name}", "bold"))
        lines.append(self._color("═" * 60, "blue"))
        
        details = [
            ("PID", info.pid),
            ("Parent PID", info.ppid),
            ("Name", info.name),
            ("Status", info.status),
            ("User", info.username),
            ("Executable", info.exe or "N/A"),
            ("Working Directory", info.cwd or "N/A"),
            ("Memory (RSS)", self.format_bytes(info.memory_rss)),
            ("Memory (VMS)", self.format_bytes(info.memory_vms)),
            ("Memory %", f"{info.memory_percent:.2f}%"),
            ("Threads", info.threads),
            ("Open Files", info.open_files),
            ("Connections", info.connections),
            ("Created", datetime.fromtimestamp(info.created).strftime("%Y-%m-%d %H:%M:%S")),
            ("Command Line", info.cmdline),
        ]
        
        for key, value in details:
            lines.append(f"  {self._color(key + ':', 'gray'):<20} {value}")
        
        return "\n".join(lines)
    
    def startup_analysis(self, analysis: Dict[str, Any]) -> str:
        """Format startup analysis"""
        lines = []
        lines.append(self._color("═" * 60, "green"))
        lines.append(self._color("  Process Startup Analysis", "bold"))
        lines.append(self._color("═" * 60, "green"))
        
        lines.append(f"\n  {self._color('Process:', 'gray')} {analysis.get('name', 'N/A')} (PID: {analysis.get('pid', 'N/A')})")
        lines.append(f"  {self._color('Executable:', 'gray')} {analysis.get('exe', 'N/A')}")
        lines.append(f"  {self._color('Working Dir:', 'gray')} {analysis.get('cwd', 'N/A')}")
        lines.append(f"  {self._color('User:', 'gray')} {analysis.get('user', 'N/A')}")
        lines.append(f"  {self._color('Created:', 'gray')} {analysis.get('created', 'N/A')}")
        
        reason = analysis.get('startup_reason', 'Unknown')
        reason_color = 'yellow' if 'Unknown' in reason else 'green'
        lines.append(f"\n  {self._color('Startup Reason:', 'bold')} {self._color(reason, reason_color)}")
        
        ancestors = analysis.get('ancestors', [])
        if ancestors:
            lines.append(f"\n  {self._color('Ancestor Chain:', 'bold')}")
            for i, ancestor in enumerate(ancestors):
                indent = "    " + "  " * i
                name = ancestor.get('name', 'N/A')
                pid = ancestor.get('pid', 'N/A')
                cmdline = ancestor.get('cmdline', '')
                lines.append(f"{indent}└─ {name} (PID: {pid})")
                if cmdline and cmdline != name:
                    lines.append(f"{indent}   {self._color(cmdline[:60], 'gray')}")
        
        return "\n".join(lines)
    
    def system_stats(self, stats: Dict[str, Any]) -> str:
        """Format system statistics"""
        lines = []
        lines.append(self._color("═" * 60, "magenta"))
        lines.append(self._color("  System Statistics", "bold"))
        lines.append(self._color("═" * 60, "magenta"))
        
        lines.append(f"\n  {self._color('Total Processes:', 'gray'):<25} {stats.get('total_processes', 0)}")
        lines.append(f"  {self._color('Total Threads:', 'gray'):<25} {stats.get('total_threads', 0)}")
        
        mem_used = stats.get('total_memory_used', 0)
        mem_total = stats.get('total_memory_available', 0)
        mem_pct = stats.get('memory_usage_percent', 0)
        
        mem_color = "green" if mem_pct < 50 else "yellow" if mem_pct < 80 else "red"
        lines.append(f"  {self._color('Memory Usage:', 'gray'):<25} {self.format_bytes(mem_used)} / {self.format_bytes(mem_total)} ({self._color(f'{mem_pct:.1f}%', mem_color)})")
        
        lines.append(f"  {self._color('Total Open Files:', 'gray'):<25} {stats.get('total_open_files', 0):,}")
        lines.append(f"  {self._color('Total Connections:', 'gray'):<25} {stats.get('total_connections', 0):,}")
        
        top_procs = stats.get('top_memory_processes', [])
        if top_procs:
            lines.append(f"\n  {self._color('Top Memory Consumers:', 'bold')}")
            for i, p in enumerate(top_procs[:5], 1):
                mem_str = self.format_bytes(p.memory_rss)
                lines.append(f"    {i}. {p.name:<20} {mem_str:>10} ({p.memory_percent:.1f}%)")
        
        return "\n".join(lines)
    
    def anomalies(self, anomalies: List[Dict[str, Any]]) -> str:
        """Format anomaly list"""
        if not anomalies:
            return self._color("✓ No anomalies detected", "green")
        
        lines = []
        lines.append(self._color("⚠ Anomalies Detected", "yellow"))
        
        for a in anomalies:
            severity = a.get('severity', 'info')
            color = 'yellow' if severity == 'warning' else 'red'
            icon = '⚠' if severity == 'warning' else '✖'
            lines.append(f"  {self._color(icon, color)} {a.get('message', '')}")
        
        return "\n".join(lines)
    
    def json_output(self, data: Any) -> str:
        """Format as JSON"""
        return json.dumps(data, indent=2, default=str)
