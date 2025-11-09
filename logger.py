"""
Logging system for completed alerts
"""
import json
import logging
from datetime import datetime
from pathlib import Path
from config import LOGS_DIR


class AlertLogger:
    """Handles logging of completed alerts"""

    def __init__(self):
        self.log_file = LOGS_DIR / f"alerts_{datetime.now().strftime('%Y%m%d')}.json"
        self.setup_logging()

    def setup_logging(self):
        """Setup Python logging"""
        logging.basicConfig(
            level=logging.INFO,
            format='%(asctime)s - %(levelname)s - %(message)s',
            handlers=[
                logging.FileHandler(LOGS_DIR / "scheduler.log"),
                logging.StreamHandler()
            ]
        )
        self.logger = logging.getLogger(__name__)

    def log_alert(self, reminder_id, title, message, scheduled_time, actual_time=None):
        """
        Log a completed alert

        Args:
            reminder_id: Unique identifier for the reminder
            title: Title of the alert
            message: Message content
            scheduled_time: When it was scheduled to trigger
            actual_time: When it actually triggered (defaults to now)
        """
        if actual_time is None:
            actual_time = datetime.now()

        log_entry = {
            "reminder_id": reminder_id,
            "title": title,
            "message": message,
            "scheduled_time": scheduled_time.isoformat() if hasattr(scheduled_time, 'isoformat') else str(scheduled_time),
            "actual_time": actual_time.isoformat() if hasattr(actual_time, 'isoformat') else str(actual_time),
            "timestamp": datetime.now().isoformat()
        }

        # Append to daily log file
        logs = []
        if self.log_file.exists():
            with open(self.log_file, 'r') as f:
                try:
                    logs = json.load(f)
                except json.JSONDecodeError:
                    logs = []

        logs.append(log_entry)

        with open(self.log_file, 'w') as f:
            json.dump(logs, f, indent=2)

        self.logger.info(f"Alert logged: {title} - {message}")

    def get_today_logs(self):
        """Get all logs from today"""
        if not self.log_file.exists():
            return []

        with open(self.log_file, 'r') as f:
            try:
                return json.load(f)
            except json.JSONDecodeError:
                return []

    def get_logs_by_date(self, date):
        """
        Get logs for a specific date

        Args:
            date: datetime object or string in YYYYMMDD format
        """
        if isinstance(date, datetime):
            date_str = date.strftime('%Y%m%d')
        else:
            date_str = date

        log_file = LOGS_DIR / f"alerts_{date_str}.json"
        if not log_file.exists():
            return []

        with open(log_file, 'r') as f:
            try:
                return json.load(f)
            except json.JSONDecodeError:
                return []
