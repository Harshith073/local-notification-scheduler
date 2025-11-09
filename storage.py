"""
Storage system for saving and loading reminders
"""
import json
from datetime import datetime
from pathlib import Path
from config import REMINDERS_FILE


class ReminderStorage:
    """Handles persistent storage of reminders"""

    def __init__(self):
        self.reminders_file = REMINDERS_FILE

    def save_reminders(self, reminders):
        """
        Save reminders to JSON file

        Args:
            reminders: List of reminder dictionaries
        """
        try:
            # Convert datetime objects to ISO format strings
            serializable_reminders = []
            for reminder in reminders:
                r = reminder.copy()
                if isinstance(r.get('scheduled_time'), datetime):
                    r['scheduled_time'] = r['scheduled_time'].isoformat()
                if isinstance(r.get('created_at'), datetime):
                    r['created_at'] = r['created_at'].isoformat()
                if isinstance(r.get('last_triggered'), datetime):
                    r['last_triggered'] = r['last_triggered'].isoformat()
                serializable_reminders.append(r)

            with open(self.reminders_file, 'w') as f:
                json.dump(serializable_reminders, f, indent=2)
            return True
        except Exception as e:
            print(f"Error saving reminders: {e}")
            return False

    def load_reminders(self):
        """
        Load reminders from JSON file

        Returns:
            List of reminder dictionaries
        """
        if not self.reminders_file.exists():
            return []

        try:
            with open(self.reminders_file, 'r') as f:
                reminders = json.load(f)

            # Convert ISO format strings back to datetime objects
            for reminder in reminders:
                if 'scheduled_time' in reminder and isinstance(reminder['scheduled_time'], str):
                    reminder['scheduled_time'] = datetime.fromisoformat(reminder['scheduled_time'])
                if 'created_at' in reminder and isinstance(reminder['created_at'], str):
                    reminder['created_at'] = datetime.fromisoformat(reminder['created_at'])
                if 'last_triggered' in reminder and reminder['last_triggered']:
                    reminder['last_triggered'] = datetime.fromisoformat(reminder['last_triggered'])

            return reminders
        except Exception as e:
            print(f"Error loading reminders: {e}")
            return []

    def clear_all(self):
        """Clear all reminders"""
        try:
            if self.reminders_file.exists():
                self.reminders_file.unlink()
            return True
        except Exception as e:
            print(f"Error clearing reminders: {e}")
            return False
