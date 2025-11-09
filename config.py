"""
Configuration settings for the Local Notification Scheduler
"""
import os
from pathlib import Path

# Base directory
BASE_DIR = Path(__file__).parent

# Data directory for storing reminders and logs
DATA_DIR = BASE_DIR / "data"
REMINDERS_FILE = DATA_DIR / "reminders.json"
LOGS_DIR = DATA_DIR / "logs"

# Create necessary directories
DATA_DIR.mkdir(exist_ok=True)
LOGS_DIR.mkdir(exist_ok=True)

# Notification settings
DEFAULT_NOTIFICATION_TITLE = "Reminder Alert"
DEFAULT_SOUND = True
NOTIFICATION_TIMEOUT = 10  # seconds

# Scheduler settings
CHECK_INTERVAL = 1  # seconds between scheduler checks
