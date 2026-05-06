import os
import time
from collections import deque


class DirectoryMonitor:
    """Class-based file system monitor with recursive monitoring and deletion detection."""

    def __init__(self):
        """Initialize the monitor with empty state."""
        self.previous_snapshot = {}
        self._event_timestamps = deque()
        self._ema_rate = None  # None means uninitialized, not 0.0

    def take_snapshot(self, directory, recursive=True):
        """Take a snapshot of file mtimes in directory (optionally recursive).
        
        Args:
            directory: Root directory to snapshot.
            recursive: If True, recursively include all subdirectories.
            
        Returns:
            Dictionary mapping absolute file paths to mtime values.
        """
        snapshot = {}
        if recursive:
            for root, dirs, files in os.walk(directory):
                for file in files:
                    path = os.path.join(root, file)
                    if os.path.isfile(path):
                        try:
                            snapshot[path] = os.path.getmtime(path)
                        except (OSError, IOError):
                            # Skip files that cannot be accessed
                            pass
        else:
            try:
                for file in os.listdir(directory):
                    path = os.path.join(directory, file)
                    if os.path.isfile(path):
                        try:
                            snapshot[path] = os.path.getmtime(path)
                        except (OSError, IOError):
                            pass
            except (OSError, IOError):
                pass
        return snapshot

    def count_changes(self, directory, recursive=True):
        """Detect new, modified, and deleted files since last call.
        
        Records event timestamps for all detected changes.
        
        Args:
            directory: Directory to monitor.
            recursive: If True, monitor recursively.
            
        Returns:
            Dictionary with keys 'new', 'modified', 'deleted' mapping to counts.
        """
        now = time.time()
        current_snapshot = self.take_snapshot(directory, recursive=recursive)

        changes = {'new': 0, 'modified': 0, 'deleted': 0}

        # Detect new and modified files
        for path, mtime in current_snapshot.items():
            if path not in self.previous_snapshot:
                changes['new'] += 1
                self._event_timestamps.append(now)
            elif self.previous_snapshot[path] != mtime:
                changes['modified'] += 1
                self._event_timestamps.append(now)

        # Detect deleted files
        for path in self.previous_snapshot:
            if path not in current_snapshot:
                changes['deleted'] += 1
                self._event_timestamps.append(now)

        self.previous_snapshot = current_snapshot
        total_changes = changes['new'] + changes['modified'] + changes['deleted']
        return total_changes

    def count_changes_dict(self, directory, recursive=True):
        """Detect new, modified, and deleted files since last call (dict return).
        
        Args:
            directory: Directory to monitor.
            recursive: If True, monitor recursively.
            
        Returns:
            Dictionary with 'new', 'modified', 'deleted' counts.
        """
        now = time.time()
        current_snapshot = self.take_snapshot(directory, recursive=recursive)

        changes = {'new': 0, 'modified': 0, 'deleted': 0}

        # Detect new and modified files
        for path, mtime in current_snapshot.items():
            if path not in self.previous_snapshot:
                changes['new'] += 1
                self._event_timestamps.append(now)
            elif self.previous_snapshot[path] != mtime:
                changes['modified'] += 1
                self._event_timestamps.append(now)

        # Detect deleted files
        for path in self.previous_snapshot:
            if path not in current_snapshot:
                changes['deleted'] += 1
                self._event_timestamps.append(now)

        self.previous_snapshot = current_snapshot
        return changes

    def event_rate(self, window_seconds=1.0):
        """Return events per second over the last `window_seconds` seconds.
        
        Args:
            window_seconds: Sliding window duration in seconds.
            
        Returns:
            Event rate (events/sec).
        """
        cutoff = time.time() - window_seconds
        # Drop old timestamps from the left
        while self._event_timestamps and self._event_timestamps[0] < cutoff:
            self._event_timestamps.popleft()
        return len(self._event_timestamps) / max(window_seconds, 1e-6)

    def update_ema(self, rate, alpha=0.3):
        """Update and return the exponential moving average of the event rate.
        
        Args:
            rate: Current event rate (events/sec).
            alpha: EMA smoothing factor (0 < alpha <= 1).
            
        Returns:
            Updated EMA value.
        """
        if self._ema_rate is None:
            self._ema_rate = rate
        else:
            self._ema_rate = alpha * rate + (1 - alpha) * self._ema_rate
        return self._ema_rate

    def reset(self):
        """Reset internal state (snapshots, timestamps, EMA)."""
        self.previous_snapshot = {}
        self._event_timestamps = deque()
        self._ema_rate = None


# Global instance for backward compatibility
_default_monitor = DirectoryMonitor()

previous_snapshot = {}
_event_timestamps = deque()
_ema_rate = 0.0


def take_snapshot(directory):
    """Legacy function: take a snapshot of file mtimes in directory (non-recursive)."""
    return _default_monitor.take_snapshot(directory, recursive=False)


def count_changes(directory):
    """Legacy function: detect new/modified files since last call.
    
    Returns the raw number of changes detected in this poll (int).
    Separately call `event_rate(window_seconds)` to get events/sec over a window.
    """
    global previous_snapshot, _event_timestamps
    now = time.time()
    current_snapshot = take_snapshot(directory)

    changes = 0
    for path, mtime in current_snapshot.items():
        if path not in previous_snapshot:
            changes += 1
            _event_timestamps.append(now)
        elif previous_snapshot[path] != mtime:
            changes += 1
            _event_timestamps.append(now)

    previous_snapshot = current_snapshot
    return changes


def event_rate(window_seconds=1.0):
    """Legacy function: return events per second over the last `window_seconds` seconds."""
    global _event_timestamps
    cutoff = time.time() - window_seconds
    # drop old timestamps from the left
    while _event_timestamps and _event_timestamps[0] < cutoff:
        _event_timestamps.popleft()
    return len(_event_timestamps) / max(window_seconds, 1e-6)


def update_ema(rate, alpha=0.3):
    """Legacy function: update and return the exponential moving average of the event rate."""
    global _ema_rate
    if _ema_rate == 0.0:
        _ema_rate = rate
    else:
        _ema_rate = alpha * rate + (1 - alpha) * _ema_rate
    return _ema_rate


def reset():
    """Legacy function: reset internal state (snapshots, timestamps, EMA)."""
    global previous_snapshot, _event_timestamps, _ema_rate
    previous_snapshot = {}
    _event_timestamps = deque()
    _ema_rate = 0.0
