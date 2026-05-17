"""
Core process analysis and monitoring functionality
"""

import os
import sys
import time
import json
import re
from datetime import datetime
from pathlib import Path
from typing import Dict, List, Optional, Tuple, Any
from dataclasses import dataclass, asdict
from collections import defaultdict


@dataclass
class ProcessInfo:
    """Process information data structure"""
    pid: int
    ppid: int
    name: str
    cmdline: str
    cpu_percent: float
    memory_percent: float
    memory_rss: int  # bytes
    memory_vms: int  # bytes
    status: str
    created: float  # timestamp
    username: str
    cwd: str
    exe: str
    open_files: int
    connections: int
    threads: int
    
    def to_dict(self) -> Dict[str, Any]:
        return asdict(self)


@dataclass
class ProcessTreeNode:
    """Process tree node for dependency analysis"""
    process: ProcessInfo
    children: List['ProcessTreeNode']
    depth: int = 0
    
    def to_dict(self) -> Dict[str, Any]:
        return {
            'process': self.process.to_dict(),
            'children': [c.to_dict() for c in self.children],
            'depth': self.depth
        }


class ProcessAnalyzer:
    """Main process analysis engine"""
    
    def __init__(self):
        self.proc_path = Path("/proc")
        self._boot_time = self._get_boot_time()
        
    def _get_boot_time(self) -> float:
        """Get system boot time"""
        try:
            with open("/proc/stat", "r") as f:
                for line in f:
                    if line.startswith("btime"):
                        return float(line.split()[1])
        except:
            return time.time() - 86400  # fallback
        return time.time() - 86400
    
    def _read_proc_file(self, pid: int, filename: str) -> str:
        """Read a file from /proc/<pid>/"""
        try:
            with open(self.proc_path / str(pid) / filename, "r") as f:
                return f.read()
        except (IOError, OSError, PermissionError):
            return ""
    
    def _parse_status(self, pid: int) -> Dict[str, str]:
        """Parse /proc/<pid>/status file"""
        content = self._read_proc_file(pid, "status")
        result = {}
        for line in content.split("\n"):
            if ":" in line:
                key, value = line.split(":", 1)
                result[key.strip()] = value.strip()
        return result
    
    def _parse_stat(self, pid: int) -> List[str]:
        """Parse /proc/<pid>/stat file"""
        content = self._read_proc_file(pid, "stat")
        # Handle process names with spaces in parentheses
        match = re.match(r"(\d+) \((.*)\) (.*)", content)
        if match:
            pid_str, name, rest = match.groups()
            return [pid_str, name] + rest.split()
        return content.split()
    
    def _parse_cmdline(self, pid: int) -> str:
        """Parse /proc/<pid>/cmdline file"""
        content = self._read_proc_file(pid, "cmdline")
        # cmdline is null-separated
        return " ".join(content.split("\x00")).strip()
    
    def _get_process_cpu_time(self, pid: int) -> Tuple[float, float]:
        """Get process CPU time (user, system)"""
        stat = self._parse_stat(pid)
        if len(stat) >= 15:
            try:
                utime = float(stat[13]) / os.sysconf(os.sysconf_names['SC_CLK_TCK'])
                stime = float(stat[14]) / os.sysconf(os.sysconf_names['SC_CLK_TCK'])
                return utime, stime
            except (ValueError, IndexError):
                pass
        return 0.0, 0.0
    
    def _get_memory_info(self, pid: int) -> Tuple[int, int]:
        """Get memory info (rss, vms) in bytes"""
        status = self._parse_status(pid)
        rss = 0
        vms = 0
        
        if "VmRSS" in status:
            try:
                rss = int(status["VmRSS"].split()[0]) * 1024
            except (ValueError, IndexError):
                pass
        
        if "VmSize" in status:
            try:
                vms = int(status["VmSize"].split()[0]) * 1024
            except (ValueError, IndexError):
                pass
                
        return rss, vms
    
    def _get_process_create_time(self, pid: int) -> float:
        """Get process creation time"""
        stat = self._parse_stat(pid)
        if len(stat) >= 22:
            try:
                starttime = float(stat[21]) / os.sysconf(os.sysconf_names['SC_CLK_TCK'])
                return self._boot_time + starttime
            except (ValueError, IndexError):
                pass
        return 0.0
    
    def _count_open_files(self, pid: int) -> int:
        """Count open file descriptors"""
        fd_path = self.proc_path / str(pid) / "fd"
        try:
            return len(list(fd_path.iterdir()))
        except (IOError, OSError, PermissionError):
            return 0
    
    def _count_connections(self, pid: int) -> int:
        """Count network connections"""
        count = 0
        for proto in ["tcp", "tcp6", "udp", "udp6"]:
            content = self._read_proc_file(pid, f"net/{proto}")
            # Skip header line
            lines = content.strip().split("\n")
            if len(lines) > 1:
                count += len(lines) - 1
        return count
    
    def _get_cwd(self, pid: int) -> str:
        """Get current working directory"""
        try:
            return os.readlink(self.proc_path / str(pid) / "cwd")
        except (IOError, OSError, PermissionError):
            return ""
    
    def _get_exe(self, pid: int) -> str:
        """Get executable path"""
        try:
            return os.readlink(self.proc_path / str(pid) / "exe")
        except (IOError, OSError, PermissionError):
            return ""
    
    def _get_username(self, pid: int) -> str:
        """Get process owner username"""
        try:
            uid = os.stat(self.proc_path / str(pid)).st_uid
            import pwd
            return pwd.getpwuid(uid).pw_name
        except (KeyError, OSError):
            return str(uid) if 'uid' in dir() else "unknown"
    
    def get_process_info(self, pid: int) -> Optional[ProcessInfo]:
        """Get detailed information about a process"""
        try:
            # Check if process exists
            if not (self.proc_path / str(pid)).exists():
                return None
            
            stat = self._parse_stat(pid)
            status = self._parse_status(pid)
            
            if len(stat) < 4:
                return None
            
            name = stat[1]
            ppid = int(stat[3])
            
            cmdline = self._parse_cmdline(pid)
            if not cmdline:
                cmdline = name
            
            rss, vms = self._get_memory_info(pid)
            
            # Calculate memory percentage
            try:
                with open("/proc/meminfo", "r") as f:
                    mem_total = 0
                    for line in f:
                        if line.startswith("MemTotal:"):
                            mem_total = int(line.split()[1]) * 1024
                            break
                memory_percent = (rss / mem_total * 100) if mem_total > 0 else 0
            except:
                memory_percent = 0
            
            # Get CPU percentage (simplified)
            utime, stime = self._get_process_cpu_time(pid)
            cpu_percent = 0.0  # Would need previous measurement for accurate %
            
            return ProcessInfo(
                pid=pid,
                ppid=ppid,
                name=name,
                cmdline=cmdline,
                cpu_percent=cpu_percent,
                memory_percent=memory_percent,
                memory_rss=rss,
                memory_vms=vms,
                status=status.get("State", "").split()[0] if status.get("State") else "?",
                created=self._get_process_create_time(pid),
                username=self._get_username(pid),
                cwd=self._get_cwd(pid),
                exe=self._get_exe(pid),
                open_files=self._count_open_files(pid),
                connections=self._count_connections(pid),
                threads=int(status.get("Threads", "0")) if status.get("Threads") else 0
            )
        except Exception as e:
            return None
    
    def list_processes(self) -> List[ProcessInfo]:
        """List all running processes"""
        processes = []
        for entry in self.proc_path.iterdir():
            if entry.name.isdigit():
                pid = int(entry.name)
                info = self.get_process_info(pid)
                if info:
                    processes.append(info)
        return processes
    
    def find_process_by_name(self, name: str) -> List[ProcessInfo]:
        """Find processes by name (partial match)"""
        all_processes = self.list_processes()
        name_lower = name.lower()
        return [p for p in all_processes if name_lower in p.name.lower()]
    
    def find_process_by_pid(self, pid: int) -> Optional[ProcessInfo]:
        """Find process by PID"""
        return self.get_process_info(pid)
    
    def build_process_tree(self, root_pid: Optional[int] = None) -> List[ProcessTreeNode]:
        """Build process tree from process list"""
        processes = self.list_processes()
        process_map = {p.pid: p for p in processes}
        
        # Build parent -> children mapping
        children_map: Dict[int, List[int]] = defaultdict(list)
        for p in processes:
            children_map[p.ppid].append(p.pid)
        
        def build_node(pid: int, depth: int = 0) -> Optional[ProcessTreeNode]:
            if pid not in process_map:
                return None
            process = process_map[pid]
            node = ProcessTreeNode(
                process=process,
                children=[],
                depth=depth
            )
            for child_pid in children_map.get(pid, []):
                child_node = build_node(child_pid, depth + 1)
                if child_node:
                    node.children.append(child_node)
            return node
        
        if root_pid:
            node = build_node(root_pid)
            return [node] if node else []
        else:
            # Find root processes (PPID is 0 or 1, or parent doesn't exist)
            roots = []
            for p in processes:
                if p.ppid == 0 or p.ppid == 1 or p.ppid not in process_map:
                    node = build_node(p.pid)
                    if node:
                        roots.append(node)
            return roots
    
    def get_process_ancestors(self, pid: int) -> List[ProcessInfo]:
        """Get ancestor chain of a process"""
        ancestors = []
        current_pid = pid
        seen = set()
        
        while current_pid > 0 and current_pid not in seen:
            seen.add(current_pid)
            info = self.get_process_info(current_pid)
            if info:
                ancestors.append(info)
                current_pid = info.ppid
            else:
                break
                
        return ancestors
    
    def analyze_process_startup(self, pid: int) -> Dict[str, Any]:
        """Analyze how a process was started"""
        info = self.get_process_info(pid)
        if not info:
            return {"error": f"Process {pid} not found"}
        
        ancestors = self.get_process_ancestors(pid)
        
        analysis = {
            "pid": pid,
            "name": info.name,
            "cmdline": info.cmdline,
            "exe": info.exe,
            "cwd": info.cwd,
            "user": info.username,
            "created": datetime.fromtimestamp(info.created).isoformat(),
            "ancestors": [
                {
                    "pid": a.pid,
                    "name": a.name,
                    "cmdline": a.cmdline[:100] + "..." if len(a.cmdline) > 100 else a.cmdline
                }
                for a in ancestors[1:]  # Exclude self
            ],
            "startup_reason": self._infer_startup_reason(info, ancestors)
        }
        
        return analysis
    
    def _infer_startup_reason(self, info: ProcessInfo, ancestors: List[ProcessInfo]) -> str:
        """Infer why a process was started"""
        if len(ancestors) <= 1:
            return "System boot process"
        
        parent = ancestors[1] if len(ancestors) > 1 else None
        
        if not parent:
            return "Unknown"
        
        parent_name = parent.name.lower()
        
        if parent_name in ["systemd", "init", "launchd"]:
            return f"System service (started by {parent.name})"
        elif parent_name in ["sshd", "openssh-server"]:
            return "Remote SSH session"
        elif parent_name in ["cron", "crond", "anacron"]:
            return "Scheduled task (cron)"
        elif parent_name in ["bash", "zsh", "fish", "sh"]:
            return "Interactive shell session"
        elif "terminal" in parent_name or parent_name in ["gnome-terminal", "konsole", "xterm", "alacritty"]:
            return "Terminal emulator"
        elif parent_name in ["dockerd", "containerd"]:
            return "Container runtime"
        elif parent_name in ["code", "vscode", "vscodium"]:
            return "VS Code extension or task"
        elif "chrome" in parent_name or "firefox" in parent_name or "safari" in parent_name:
            return "Browser subprocess"
        else:
            return f"Spawned by {parent.name}"
    
    def get_system_stats(self) -> Dict[str, Any]:
        """Get overall system statistics"""
        processes = self.list_processes()
        
        total_memory = 0
        try:
            with open("/proc/meminfo", "r") as f:
                for line in f:
                    if line.startswith("MemTotal:"):
                        total_memory = int(line.split()[1]) * 1024
                        break
        except:
            pass
        
        total_rss = sum(p.memory_rss for p in processes)
        
        return {
            "total_processes": len(processes),
            "total_threads": sum(p.threads for p in processes),
            "total_memory_used": total_rss,
            "total_memory_available": total_memory,
            "memory_usage_percent": (total_rss / total_memory * 100) if total_memory > 0 else 0,
            "total_open_files": sum(p.open_files for p in processes),
            "total_connections": sum(p.connections for p in processes),
            "top_memory_processes": sorted(processes, key=lambda p: p.memory_rss, reverse=True)[:10],
            "timestamp": datetime.now().isoformat()
        }
