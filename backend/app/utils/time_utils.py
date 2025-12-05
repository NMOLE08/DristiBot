"""
Time utilities for managing session windows and time-based operations.
"""

from datetime import datetime, timedelta
from typing import Tuple


def get_time_window(days: int = 4) -> Tuple[datetime, datetime]:
    """
    Get a time window for the last N days.
    
    Args:
        days: Number of days to look back (default 4)
        
    Returns:
        Tuple of (start_time, end_time) for the window
    """
    end_time = datetime.utcnow()
    start_time = end_time - timedelta(days=days)
    
    return start_time, end_time


def is_within_window(timestamp: datetime, days: int = 4) -> bool:
    """
    Check if a timestamp is within the last N days.
    
    Args:
        timestamp: The timestamp to check
        days: Number of days for the window
        
    Returns:
        True if timestamp is within the window, False otherwise
    """
    start_time, end_time = get_time_window(days)
    return start_time <= timestamp <= end_time


def format_timestamp(dt: datetime) -> str:
    """
    Format a datetime object as a human-readable string.
    
    Args:
        dt: Datetime to format
        
    Returns:
        Formatted string
    """
    return dt.strftime("%Y-%m-%d %H:%M:%S UTC")


def time_ago(dt: datetime) -> str:
    """
    Get a human-readable "time ago" string.
    
    Args:
        dt: Datetime to compare
        
    Returns:
        String like "2 hours ago", "3 days ago"
    """
    now = datetime.utcnow()
    diff = now - dt
    
    seconds = diff.total_seconds()
    
    if seconds < 60:
        return "just now"
    elif seconds < 3600:
        minutes = int(seconds / 60)
        return f"{minutes} minute{'s' if minutes != 1 else ''} ago"
    elif seconds < 86400:
        hours = int(seconds / 3600)
        return f"{hours} hour{'s' if hours != 1 else ''} ago"
    else:
        days = int(seconds / 86400)
        return f"{days} day{'s' if days != 1 else ''} ago"
