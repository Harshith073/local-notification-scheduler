"""
Core reminder scheduler using sched library
"""
import sched
import time
import threading
import uuid
from datetime import datetime, timedelta
from dateutil import rrule
from notification_handler import NotificationHandler
from logger import AlertLogger
from storage import ReminderStorage


class ReminderScheduler:
    """Main scheduler for managing and triggering reminders"""

    def __init__(self):
        self.scheduler = sched.scheduler(time.time, time.sleep)
        self.reminders = []
        self.storage = ReminderStorage()
        self.notifier = NotificationHandler()
        self.logger = AlertLogger()
        self.running = False
        self.scheduler_thread = None

        # Load existing reminders
        self.reminders = self.storage.load_reminders()

    def add_reminder(self, title, message, scheduled_time, recurring=None, sound=True):
        """
        Add a new reminder

        Args:
            title: Reminder title
            message: Reminder message
            scheduled_time: datetime object for when to trigger
            recurring: Optional dict with recurrence rules
                      {'type': 'daily'|'weekly'|'monthly', 'interval': int, 'end_date': datetime}
            sound: Whether to play sound

        Returns:
            reminder_id: Unique identifier for this reminder
        """
        reminder_id = str(uuid.uuid4())

        reminder = {
            'id': reminder_id,
            'title': title,
            'message': message,
            'scheduled_time': scheduled_time,
            'recurring': recurring,
            'sound': sound,
            'active': True,
            'created_at': datetime.now(),
            'last_triggered': None
        }

        self.reminders.append(reminder)
        self.storage.save_reminders(self.reminders)

        self.logger.logger.info(f"Added reminder: {title} at {scheduled_time}")
        return reminder_id

    def remove_reminder(self, reminder_id):
        """Remove a reminder by ID"""
        self.reminders = [r for r in self.reminders if r['id'] != reminder_id]
        self.storage.save_reminders(self.reminders)
        self.logger.logger.info(f"Removed reminder: {reminder_id}")

    def get_reminder(self, reminder_id):
        """Get a reminder by ID"""
        for reminder in self.reminders:
            if reminder['id'] == reminder_id:
                return reminder
        return None

    def list_reminders(self, active_only=True):
        """List all reminders"""
        if active_only:
            return [r for r in self.reminders if r['active']]
        return self.reminders

    def trigger_reminder(self, reminder_id):
        """
        Trigger a specific reminder

        Args:
            reminder_id: ID of the reminder to trigger
        """
        reminder = self.get_reminder(reminder_id)
        if not reminder or not reminder['active']:
            return

        # Send notification
        self.notifier.enable_sound = reminder.get('sound', True)
        self.notifier.send_notification(reminder['title'], reminder['message'])

        # Log the alert
        self.logger.log_alert(
            reminder['id'],
            reminder['title'],
            reminder['message'],
            reminder['scheduled_time']
        )

        # Update last triggered time
        reminder['last_triggered'] = datetime.now()

        # Handle recurring reminders
        if reminder.get('recurring'):
            next_time = self._calculate_next_occurrence(reminder)
            if next_time:
                reminder['scheduled_time'] = next_time
                self.logger.logger.info(f"Rescheduled recurring reminder to {next_time}")
            else:
                # End date reached or no more occurrences
                reminder['active'] = False
                self.logger.logger.info(f"Recurring reminder ended: {reminder['title']}")
        else:
            # One-time reminder - mark as inactive
            reminder['active'] = False

        self.storage.save_reminders(self.reminders)

    def _calculate_next_occurrence(self, reminder):
        """
        Calculate the next occurrence time for a recurring reminder

        Args:
            reminder: Reminder dictionary with recurring rules

        Returns:
            datetime object for next occurrence or None if ended
        """
        recurring = reminder.get('recurring', {})
        current_time = reminder['scheduled_time']
        recurrence_type = recurring.get('type')
        interval = recurring.get('interval', 1)
        end_date = recurring.get('end_date')

        if recurrence_type == 'daily':
            next_time = current_time + timedelta(days=interval)
        elif recurrence_type == 'weekly':
            next_time = current_time + timedelta(weeks=interval)
        elif recurrence_type == 'monthly':
            # Add months (approximate with 30 days, or use dateutil)
            next_time = current_time + timedelta(days=30 * interval)
        elif recurrence_type == 'hourly':
            next_time = current_time + timedelta(hours=interval)
        elif recurrence_type == 'minutely':
            next_time = current_time + timedelta(minutes=interval)
        else:
            return None

        # Check if end date is reached
        if end_date and next_time > end_date:
            return None

        return next_time

    def _schedule_pending_reminders(self):
        """Schedule all pending reminders in the scheduler"""
        current_time = datetime.now()

        for reminder in self.reminders:
            if not reminder['active']:
                continue

            scheduled_time = reminder['scheduled_time']

            # Skip reminders scheduled in the past
            if scheduled_time <= current_time:
                # Trigger immediately if just missed
                if (current_time - scheduled_time).total_seconds() < 60:
                    self.trigger_reminder(reminder['id'])
                continue

            # Calculate delay in seconds
            delay = (scheduled_time - current_time).total_seconds()

            # Schedule the reminder
            self.scheduler.enter(
                delay,
                1,
                self.trigger_reminder,
                argument=(reminder['id'],)
            )

    def start(self, background=False):
        """
        Start the scheduler

        Args:
            background: If True, run in a background thread
        """
        if self.running:
            self.logger.logger.warning("Scheduler already running")
            return

        self.running = True
        self.logger.logger.info("Starting reminder scheduler...")

        if background:
            self.scheduler_thread = threading.Thread(target=self._run_scheduler, daemon=True)
            self.scheduler_thread.start()
        else:
            self._run_scheduler()

    def _run_scheduler(self):
        """Internal method to run the scheduler loop"""
        try:
            while self.running:
                # Clear and reschedule all pending reminders
                # This is needed because sched doesn't handle dynamic additions well
                self.scheduler = sched.scheduler(time.time, time.sleep)
                self._schedule_pending_reminders()

                # Run scheduled events with a timeout
                # Check every 60 seconds for new reminders
                if self.scheduler.queue:
                    # Get the next event time
                    next_event_delay = self.scheduler.queue[0].time - time.time()
                    if next_event_delay > 60:
                        # If next event is more than 60s away, just wait 60s
                        time.sleep(60)
                    else:
                        # Run the next event
                        self.scheduler.run(blocking=False)
                        time.sleep(1)
                else:
                    # No events scheduled, wait and check again
                    time.sleep(60)

        except Exception as e:
            self.logger.logger.error(f"Scheduler error: {e}")
            self.running = False

    def stop(self):
        """Stop the scheduler"""
        self.running = False
        if self.scheduler_thread:
            self.scheduler_thread.join(timeout=5)
        self.logger.logger.info("Scheduler stopped")

    def clear_completed(self):
        """Remove all completed (inactive) reminders"""
        self.reminders = [r for r in self.reminders if r['active']]
        self.storage.save_reminders(self.reminders)
        self.logger.logger.info("Cleared completed reminders")
