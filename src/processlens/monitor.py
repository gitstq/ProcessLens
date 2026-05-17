"""
Real-time process monitoring functionality
"""

import time
import json
from datetime import datetime
from typing import Dict, List, Optional, Callable
from dataclasses import dataclass
from .core import ProcessAnalyzer, ProcessInfo


@dataclass
class ProcessSnapshot:
    """Process state snapshot for monitoring"""
    timestamp: float
    process: ProcessInfo
    cpu_delta: float
    io_read_delta: int
    io_write_delta: int


class ProcessMonitor:
    """Real-time process monitoring engine"""
    
    def __init__(self, analyzer: Optional[ProcessAnalyzer] = None):
        self.analyzer = analyzer or ProcessAnalyzer()
        self._history: Dict[int, List[ProcessSnapshot]] = {}
        self._running = False
        self._callbacks: List[Callable] = []
        
    def monitor_process(self, pid: int, duration: float = 60.0, interval: float = 1.0) -> List[ProcessSnapshot]:
        """Monitor a specific process for a duration"""
        snapshots = []
        start_time = time.time()
        last_cpu_time = 0
        
        while time.time() - start_time < duration:
            info = self.analyzer.get_process_info(pid)
            if not info:
                break
            
            # Calculate CPU delta (simplified)
            current_time = time.time()
            
            snapshot = ProcessSnapshot(
                timestamp=current_time,
                process=info,
                cpu_delta=0,  # Would need previous measurement
                io_read_delta=0,
                io_write_delta=0
            )
            snapshots.append(snapshot)
            
            # Trigger callbacks
            for callback in self._callbacks:
                callback(snapshot)
            
            time.sleep(interval)
        
        return snapshots
    
    def monitor_system(self, duration: float = 60.0, interval: float = 1.0) -> Dict[int, List[ProcessSnapshot]]:
        """Monitor all processes"""
        history: Dict[int, List[ProcessSnapshot]] = {}
        start_time = time.time()
        
        while time.time() - start_time < duration:
            processes = self.analyzer.list_processes()
            current_time = time.time()
            
            for proc in processes:
                if proc.pid not in history:
                    history[proc.pid] = []
                
                snapshot = ProcessSnapshot(
                    timestamp=current_time,
                    process=proc,
                    cpu_delta=0,
                    io_read_delta=0,
                    io_write_delta=0
                )
                history[proc.pid].append(snapshot)
            
            time.sleep(interval)
        
        return history
    
    def watch_process(self, pid: int, callback: Callable[[ProcessSnapshot], None], interval: float = 1.0):
        """Watch a process continuously with callback"""
        self._callbacks.append(callback)
        try:
            while True:
                info = self.analyzer.get_process_info(pid)
                if not info:
                    break
                
                snapshot = ProcessSnapshot(
                    timestamp=time.time(),
                    process=info,
                    cpu_delta=0,
                    io_read_delta=0,
                    io_write_delta=0
                )
                callback(snapshot)
                time.sleep(interval)
        finally:
            self._callbacks.remove(callback)
    
    def get_resource_trends(self, pid: int, window: int = 60) -> Dict[str, List[float]]:
        """Get resource usage trends for a process"""
        if pid not in self._history:
            return {"memory": [], "cpu": [], "timestamps": []}
        
        history = self._history[pid][-window:]
        return {
            "memory": [s.process.memory_rss / (1024 * 1024) for s in history],  # MB
            "cpu": [s.process.cpu_percent for s in history],
            "timestamps": [s.timestamp for s in history]
        }
    
    def detect_anomalies(self, pid: int, threshold_memory: float = 80.0) -> List[Dict]:
        """Detect resource usage anomalies"""
        info = self.analyzer.get_process_info(pid)
        if not info:
            return []
        
        anomalies = []
        
        if info.memory_percent > threshold_memory:
            anomalies.append({
                "type": "high_memory",
                "severity": "warning" if info.memory_percent < 90 else "critical",
                "value": info.memory_percent,
                "threshold": threshold_memory,
                "message": f"Process using {info.memory_percent:.1f}% of system memory"
            })
        
        if info.open_files > 1000:
            anomalies.append({
                "type": "many_open_files",
                "severity": "warning",
                "value": info.open_files,
                "threshold": 1000,
                "message": f"Process has {info.open_files} open file descriptors"
            })
        
        if info.connections > 100:
            anomalies.append({
                "type": "many_connections",
                "severity": "warning",
                "value": info.connections,
                "threshold": 100,
                "message": f"Process has {info.connections} network connections"
            })
        
        return anomalies
