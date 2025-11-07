"""
Error recovery and robustness system for Candy Crush AI
Handles failures, recovers from errors, and maintains stability
"""
import time
import logging
import threading
from typing import Dict, List, Optional, Callable
from datetime import datetime, timedelta
from enum import Enum
import psutil

logger = logging.getLogger(__name__)


class ErrorType(Enum):
    """Types of errors that can occur"""
    SCREEN_CAPTURE_FAILURE = "screen_capture_failure"
    GRID_DETECTION_FAILURE = "grid_detection_failure"
    CANDY_DETECTION_FAILURE = "candy_detection_failure"
    MOVE_EXECUTION_FAILURE = "move_execution_failure"
    GAME_WINDOW_LOST = "game_window_lost"
    SYSTEM_RESOURCE_LOW = "system_resource_low"
    UNEXPECTED_ERROR = "unexpected_error"


class RecoveryAction(Enum):
    """Recovery actions that can be taken"""
    RETRY_OPERATION = "retry_operation"
    RESTART_COMPONENT = "restart_component"
    RECALIBRATE_SYSTEM = "recalibrate_system"
    PAUSE_AND_WAIT = "pause_and_wait"
    GRACEFUL_SHUTDOWN = "graceful_shutdown"
    SWITCH_TO_SAFE_MODE = "switch_to_safe_mode"


class ErrorRecoverySystem:
    """Handles error recovery and system robustness"""

    def __init__(self):
        """Initialize error recovery system"""
        # Error tracking
        self.error_history = []
        self.error_counts = {}
        self.recovery_attempts = {}

        # Recovery configuration
        self.max_retries = {
            ErrorType.SCREEN_CAPTURE_FAILURE: 3,
            ErrorType.GRID_DETECTION_FAILURE: 2,
            ErrorType.CANDY_DETECTION_FAILURE: 2,
            ErrorType.MOVE_EXECUTION_FAILURE: 3,
            ErrorType.GAME_WINDOW_LOST: 5,
            ErrorType.SYSTEM_RESOURCE_LOW: 1,
            ErrorType.UNEXPECTED_ERROR: 2
        }

        self.retry_delays = {
            ErrorType.SCREEN_CAPTURE_FAILURE: 1.0,
            ErrorType.GRID_DETECTION_FAILURE: 2.0,
            ErrorType.CANDY_DETECTION_FAILURE: 1.5,
            ErrorType.MOVE_EXECUTION_FAILURE: 2.0,
            ErrorType.GAME_WINDOW_LOST: 3.0,
            ErrorType.SYSTEM_RESOURCE_LOW: 5.0,
            ErrorType.UNEXPECTED_ERROR: 2.0
        }

        # System monitoring
        self.monitoring_active = False
        self.monitor_thread = None
        self.system_health_callbacks = []

        # Recovery state
        self.safe_mode_active = False
        self.recovery_in_progress = False

        logger.info("Error recovery system initialized")

    def register_error(self, error_type: ErrorType, error_details: str, component: str = "unknown") -> RecoveryAction:
        """Register an error and determine recovery action"""
        try:
            error_record = {
                'timestamp': datetime.now(),
                'error_type': error_type,
                'error_details': error_details,
                'component': component,
                'recovery_action': None
            }

            self.error_history.append(error_record)

            # Update error counts
            error_key = f"{error_type.value}_{component}"
            self.error_counts[error_key] = self.error_counts.get(error_key, 0) + 1

            # Determine recovery action
            recovery_action = self._determine_recovery_action(error_type, component)
            error_record['recovery_action'] = recovery_action

            logger.warning(f"Error registered: {error_type.value} in {component} - Action: {recovery_action.value}")

            return recovery_action

        except Exception as e:
            logger.error(f"Error registering error: {e}")
            return RecoveryAction.GRACEFUL_SHUTDOWN

    def _determine_recovery_action(self, error_type: ErrorType, component: str) -> RecoveryAction:
        """Determine the appropriate recovery action for an error"""
        error_key = f"{error_type.value}_{component}"
        error_count = self.error_counts.get(error_key, 0)
        max_retries = self.max_retries.get(error_type, 2)

        # Check if we've exceeded retry limit
        if error_count > max_retries:
            # Too many failures - escalate recovery action
            if error_type in [ErrorType.GAME_WINDOW_LOST, ErrorType.SYSTEM_RESOURCE_LOW]:
                return RecoveryAction.GRACEFUL_SHUTDOWN
            else:
                return RecoveryAction.SWITCH_TO_SAFE_MODE

        # Check recent error frequency
        recent_errors = self._get_recent_errors(error_type, minutes=5)
        if len(recent_errors) >= 3:
            return RecoveryAction.PAUSE_AND_WAIT

        # Standard recovery based on error type
        if error_type == ErrorType.SCREEN_CAPTURE_FAILURE:
            return RecoveryAction.RETRY_OPERATION
        elif error_type == ErrorType.GRID_DETECTION_FAILURE:
            return RecoveryAction.RECALIBRATE_SYSTEM
        elif error_type == ErrorType.CANDY_DETECTION_FAILURE:
            return RecoveryAction.RETRY_OPERATION
        elif error_type == ErrorType.MOVE_EXECUTION_FAILURE:
            return RecoveryAction.RETRY_OPERATION
        elif error_type == ErrorType.GAME_WINDOW_LOST:
            return RecoveryAction.RESTART_COMPONENT
        elif error_type == ErrorType.SYSTEM_RESOURCE_LOW:
            return RecoveryAction.PAUSE_AND_WAIT
        else:
            return RecoveryAction.RETRY_OPERATION

    def execute_recovery_action(self, action: RecoveryAction, error_type: ErrorType, context: Dict = None) -> bool:
        """Execute a recovery action"""
        try:
            self.recovery_in_progress = True
            logger.info(f"Executing recovery action: {action.value} for {error_type.value}")

            if action == RecoveryAction.RETRY_OPERATION:
                return self._retry_operation(error_type)

            elif action == RecoveryAction.RESTART_COMPONENT:
                return self._restart_component(error_type, context)

            elif action == RecoveryAction.RECALIBRATE_SYSTEM:
                return self._recalibrate_system(error_type, context)

            elif action == RecoveryAction.PAUSE_AND_WAIT:
                return self._pause_and_wait(error_type)

            elif action == RecoveryAction.SWITCH_TO_SAFE_MODE:
                return self._switch_to_safe_mode()

            elif action == RecoveryAction.GRACEFUL_SHUTDOWN:
                return self._graceful_shutdown()

            else:
                logger.warning(f"Unknown recovery action: {action}")
                return False

        except Exception as e:
            logger.error(f"Error executing recovery action: {e}")
            return False
        finally:
            self.recovery_in_progress = False

    def _retry_operation(self, error_type: ErrorType) -> bool:
        """Retry the failed operation with delay"""
        delay = self.retry_delays.get(error_type, 2.0)
        logger.info(f"Retrying operation after {delay}s delay")
        time.sleep(delay)
        return True

    def _restart_component(self, error_type: ErrorType, context: Dict = None) -> bool:
        """Restart the failed component"""
        if error_type == ErrorType.GAME_WINDOW_LOST:
            # Try to refocus on the game window
            logger.info("Attempting to refocus game window")
            # This would interact with the screen capture system
            return True

        logger.info(f"Component restart for {error_type.value}")
        time.sleep(3.0)
        return True

    def _recalibrate_system(self, error_type: ErrorType, context: Dict = None) -> bool:
        """Recalibrate system components"""
        if error_type == ErrorType.GRID_DETECTION_FAILURE:
            logger.info("Recalibrating grid detection system")
            # This would trigger grid analyzer recalibration
            time.sleep(5.0)
            return True

        logger.info(f"System recalibration for {error_type.value}")
        time.sleep(3.0)
        return True

    def _pause_and_wait(self, error_type: ErrorType) -> bool:
        """Pause system and wait for conditions to improve"""
        wait_time = 10.0 if error_type == ErrorType.SYSTEM_RESOURCE_LOW else 5.0
        logger.info(f"Pausing system for {wait_time}s")
        time.sleep(wait_time)
        return True

    def _switch_to_safe_mode(self) -> bool:
        """Switch to safe mode operation"""
        self.safe_mode_active = True
        logger.warning("Switching to safe mode - reduced functionality")
        return True

    def _graceful_shutdown(self) -> bool:
        """Perform graceful shutdown"""
        logger.error("Initiating graceful shutdown due to critical errors")
        # This would notify the main system to shut down cleanly
        return False

    def _get_recent_errors(self, error_type: ErrorType, minutes: int = 5) -> List[Dict]:
        """Get recent errors of a specific type"""
        cutoff_time = datetime.now() - timedelta(minutes=minutes)
        return [
            error for error in self.error_history
            if error['timestamp'] > cutoff_time and error['error_type'] == error_type
        ]

    def start_system_monitoring(self):
        """Start continuous system health monitoring"""
        if self.monitoring_active:
            return

        self.monitoring_active = True
        self.monitor_thread = threading.Thread(target=self._monitor_system_health)
        self.monitor_thread.daemon = True
        self.monitor_thread.start()
        logger.info("System health monitoring started")

    def stop_system_monitoring(self):
        """Stop system health monitoring"""
        self.monitoring_active = False
        if self.monitor_thread:
            self.monitor_thread.join(timeout=3.0)
        logger.info("System health monitoring stopped")

    def _monitor_system_health(self):
        """Monitor system health in background"""
        while self.monitoring_active:
            try:
                # Check system resources
                memory_percent = psutil.virtual_memory().percent
                cpu_percent = psutil.cpu_percent(interval=1)

                # Check for resource issues
                if memory_percent > 90:
                    self.register_error(
                        ErrorType.SYSTEM_RESOURCE_LOW,
                        f"High memory usage: {memory_percent}%",
                        "system_monitor"
                    )

                if cpu_percent > 95:
                    self.register_error(
                        ErrorType.SYSTEM_RESOURCE_LOW,
                        f"High CPU usage: {cpu_percent}%",
                        "system_monitor"
                    )

                # Notify callbacks
                for callback in self.system_health_callbacks:
                    try:
                        callback({
                            'memory_percent': memory_percent,
                            'cpu_percent': cpu_percent,
                            'timestamp': datetime.now()
                        })
                    except Exception as e:
                        logger.error(f"Error in health callback: {e}")

                time.sleep(10.0)  # Check every 10 seconds

            except Exception as e:
                logger.error(f"Error in system health monitoring: {e}")
                time.sleep(10.0)

    def add_health_callback(self, callback: Callable):
        """Add a callback for system health updates"""
        self.system_health_callbacks.append(callback)

    def is_safe_mode_active(self) -> bool:
        """Check if safe mode is active"""
        return self.safe_mode_active

    def exit_safe_mode(self):
        """Exit safe mode if conditions have improved"""
        if self.safe_mode_active:
            # Check if recent errors have decreased
            recent_errors = [
                error for error in self.error_history
                if error['timestamp'] > datetime.now() - timedelta(minutes=10)
            ]

            if len(recent_errors) < 3:
                self.safe_mode_active = False
                logger.info("Exiting safe mode - conditions improved")

    def get_error_summary(self) -> Dict:
        """Get summary of errors and recovery actions"""
        total_errors = len(self.error_history)
        recent_errors = len([
            error for error in self.error_history
            if error['timestamp'] > datetime.now() - timedelta(hours=1)
        ])

        error_type_counts = {}
        for error in self.error_history:
            error_type = error['error_type'].value
            error_type_counts[error_type] = error_type_counts.get(error_type, 0) + 1

        return {
            'total_errors': total_errors,
            'recent_errors_1h': recent_errors,
            'error_type_counts': error_type_counts,
            'safe_mode_active': self.safe_mode_active,
            'recovery_in_progress': self.recovery_in_progress,
            'monitoring_active': self.monitoring_active
        }
