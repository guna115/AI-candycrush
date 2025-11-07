"""
Performance monitoring and profiling system for Candy Crush AI
Tracks execution times, memory usage, and system performance
"""
import time
import psutil
import logging
import threading
from typing import Dict, List, Optional, Callable
from datetime import datetime
from collections import deque, defaultdict
from functools import wraps
import numpy as np

logger = logging.getLogger(__name__)


class PerformanceMonitor:
    """Monitors and tracks AI system performance"""

    def __init__(self, max_history: int = 1000):
        """Initialize performance monitor"""
        self.max_history = max_history

        # Performance metrics storage
        self.execution_times = defaultdict(deque)
        self.memory_usage = deque(maxlen=max_history)
        self.cpu_usage = deque(maxlen=max_history)
        self.frame_rates = deque(maxlen=max_history)

        # Timing data
        self.frame_start_time = None
        self.last_frame_time = time.time()

        # Counters
        self.total_frames_processed = 0
        self.total_moves_executed = 0
        self.successful_moves = 0

        # System monitoring
        self.process = psutil.Process()
        self.monitoring_active = False
        self.monitor_thread = None

        logger.info("Performance monitor initialized")

    def timer(self, operation_name: str):
        """Decorator to time function execution"""

        def decorator(func: Callable):
            @wraps(func)
            def wrapper(*args, **kwargs):
                start_time = time.time()
                try:
                    result = func(*args, **kwargs)
                    execution_time = time.time() - start_time
                    self.record_execution_time(operation_name, execution_time)
                    return result
                except Exception as e:
                    execution_time = time.time() - start_time
                    self.record_execution_time(f"{operation_name}_error", execution_time)
                    raise e

            return wrapper

        return decorator

    def record_execution_time(self, operation: str, execution_time: float):
        """Record execution time for an operation"""
        if len(self.execution_times[operation]) >= self.max_history:
            self.execution_times[operation].popleft()
        self.execution_times[operation].append(execution_time)

    def start_frame_timing(self):
        """Start timing a new frame"""
        current_time = time.time()
        if self.frame_start_time is not None:
            frame_time = current_time - self.last_frame_time
            fps = 1.0 / frame_time if frame_time > 0 else 0
            self.frame_rates.append(fps)

        self.frame_start_time = current_time
        self.last_frame_time = current_time
        self.total_frames_processed += 1

    def record_move_result(self, success: bool):
        """Record the result of a move execution"""
        self.total_moves_executed += 1
        if success:
            self.successful_moves += 1

    def start_system_monitoring(self, interval: float = 1.0):
        """Start continuous system resource monitoring"""
        if self.monitoring_active:
            return

        self.monitoring_active = True
        self.monitor_thread = threading.Thread(target=self._monitor_system_resources, args=(interval,))
        self.monitor_thread.daemon = True
        self.monitor_thread.start()
        logger.info("System monitoring started")

    def stop_system_monitoring(self):
        """Stop system resource monitoring"""
        self.monitoring_active = False
        if self.monitor_thread:
            self.monitor_thread.join(timeout=2.0)
        logger.info("System monitoring stopped")

    def _monitor_system_resources(self, interval: float):
        """Monitor system resources in background thread"""
        while self.monitoring_active:
            try:
                # Memory usage in MB
                memory_info = self.process.memory_info()
                memory_mb = memory_info.rss / 1024 / 1024
                self.memory_usage.append(memory_mb)

                # CPU usage percentage
                cpu_percent = self.process.cpu_percent()
                self.cpu_usage.append(cpu_percent)

                time.sleep(interval)

            except Exception as e:
                logger.error(f"Error monitoring system resources: {e}")
                time.sleep(interval)

    def get_performance_stats(self) -> Dict:
        """Get comprehensive performance statistics"""
        stats = {
            'frames_processed': self.total_frames_processed,
            'moves_executed': self.total_moves_executed,
            'move_success_rate': self.successful_moves / max(self.total_moves_executed, 1),
            'current_fps': self.frame_rates[-1] if self.frame_rates else 0,
            'average_fps': np.mean(self.frame_rates) if self.frame_rates else 0,
            'current_memory_mb': self.memory_usage[-1] if self.memory_usage else 0,
            'average_memory_mb': np.mean(self.memory_usage) if self.memory_usage else 0,
            'peak_memory_mb': max(self.memory_usage) if self.memory_usage else 0,
            'current_cpu_percent': self.cpu_usage[-1] if self.cpu_usage else 0,
            'average_cpu_percent': np.mean(self.cpu_usage) if self.cpu_usage else 0,
            'execution_times': {}
        }

        # Add execution time statistics
        for operation, times in self.execution_times.items():
            if times:
                stats['execution_times'][operation] = {
                    'count': len(times),
                    'average': np.mean(times),
                    'min': min(times),
                    'max': max(times),
                    'std': np.std(times)
                }

        return stats

    def get_bottlenecks(self) -> List[Dict]:
        """Identify performance bottlenecks"""
        bottlenecks = []

        # Check for slow operations
        for operation, times in self.execution_times.items():
            if times and len(times) >= 10:
                avg_time = np.mean(times)
                if avg_time > 0.5:  # Operations taking > 500ms
                    bottlenecks.append({
                        'type': 'slow_operation',
                        'operation': operation,
                        'average_time': avg_time,
                        'severity': 'high' if avg_time > 1.0 else 'medium'
                    })

        # Check FPS
        if self.frame_rates and len(self.frame_rates) >= 10:
            avg_fps = np.mean(self.frame_rates)
            if avg_fps < 5:
                bottlenecks.append({
                    'type': 'low_fps',
                    'current_fps': avg_fps,
                    'severity': 'high' if avg_fps < 2 else 'medium'
                })

        # Check memory usage
        if self.memory_usage and len(self.memory_usage) >= 10:
            current_memory = self.memory_usage[-1]
            if current_memory > 500:  # > 500MB
                bottlenecks.append({
                    'type': 'high_memory',
                    'current_memory_mb': current_memory,
                    'severity': 'high' if current_memory > 1000 else 'medium'
                })

        return bottlenecks

    def generate_report(self) -> str:
        """Generate a performance report"""
        stats = self.get_performance_stats()
        bottlenecks = self.get_bottlenecks()

        report = f"""
# Candy Crush AI Performance Report
Generated: {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}

## Summary Statistics
- Total Frames Processed: {stats['frames_processed']}
- Total Moves Executed: {stats['moves_executed']}
- Move Success Rate: {stats['move_success_rate']:.1%}

## Performance Metrics
- Current FPS: {stats['current_fps']:.1f}
- Average FPS: {stats['average_fps']:.1f}
- Current Memory: {stats['current_memory_mb']:.1f} MB
- Peak Memory: {stats['peak_memory_mb']:.1f} MB
- Current CPU: {stats['current_cpu_percent']:.1f}%

## Operation Timings
"""

        for operation, timing in stats['execution_times'].items():
            report += f"- {operation}: {timing['average']:.3f}s avg (min: {timing['min']:.3f}s, max: {timing['max']:.3f}s)\n"

        if bottlenecks:
            report += "\n## Performance Issues\n"
            for bottleneck in bottlenecks:
                report += f"- {bottleneck['type']}: {bottleneck.get('severity', 'unknown')} severity\n"
        else:
            report += "\n## Performance Status: ✅ All systems optimal\n"

        return report
