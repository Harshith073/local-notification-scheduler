#!/usr/bin/env python3
"""
Local Notification Scheduler - Main CLI Interface
A simple yet powerful offline reminder and notification system
"""
import argparse
import sys
from datetime import datetime, timedelta
from dateutil import parser as date_parser
from reminder_scheduler import ReminderScheduler
from logger import AlertLogger
import signal
import time


class ReminderCLI:
    """Command-line interface for the reminder scheduler"""

    def __init__(self):
        self.scheduler = ReminderScheduler()
        self.logger = AlertLogger()

    def add_reminder_interactive(self):
        """Interactive mode for adding a reminder"""
        print("\n=== Add New Reminder ===\n")

        title = input("Title: ").strip()
        if not title:
            print("Error: Title is required")
            return

        message = input("Message: ").strip()
        if not message:
            print("Error: Message is required")
            return

        # Get scheduled time
        print("\nScheduled time (examples: '2025-11-09 14:30', 'in 5 minutes', 'tomorrow 10am'):")
        time_input = input("> ").strip()

        try:
            scheduled_time = self._parse_time(time_input)
        except Exception as e:
            print(f"Error parsing time: {e}")
            return

        # Ask about recurrence
        recurring = None
        recur = input("\nRecurring reminder? (y/n): ").strip().lower()
        if recur == 'y':
            recurring = self._get_recurrence_rules()

        # Sound
        sound_input = input("Play sound? (y/n, default: y): ").strip().lower()
        sound = sound_input != 'n'

        # Add the reminder
        reminder_id = self.scheduler.add_reminder(
            title=title,
            message=message,
            scheduled_time=scheduled_time,
            recurring=recurring,
            sound=sound
        )

        print(f"\n✓ Reminder added successfully! (ID: {reminder_id})")
        print(f"  Scheduled for: {scheduled_time.strftime('%Y-%m-%d %H:%M:%S')}")

    def _parse_time(self, time_input):
        """Parse various time formats"""
        time_input = time_input.lower().strip()

        # Handle relative times
        if time_input.startswith('in '):
            parts = time_input[3:].split()
            if len(parts) >= 2:
                try:
                    amount = int(parts[0])
                    unit = parts[1].rstrip('s')  # Remove trailing 's'

                    if unit in ['minute', 'min']:
                        return datetime.now() + timedelta(minutes=amount)
                    elif unit in ['hour', 'hr']:
                        return datetime.now() + timedelta(hours=amount)
                    elif unit in ['day']:
                        return datetime.now() + timedelta(days=amount)
                    elif unit in ['week']:
                        return datetime.now() + timedelta(weeks=amount)
                except ValueError:
                    pass

        # Handle 'tomorrow'
        if time_input.startswith('tomorrow'):
            tomorrow = datetime.now() + timedelta(days=1)
            if len(time_input) > 8:  # Has time component
                time_part = time_input[8:].strip()
                parsed = date_parser.parse(time_part)
                return tomorrow.replace(hour=parsed.hour, minute=parsed.minute, second=0, microsecond=0)
            return tomorrow.replace(hour=9, minute=0, second=0, microsecond=0)

        # Try parsing as absolute time
        parsed = date_parser.parse(time_input)

        # If no date was specified and time is in the past, assume tomorrow
        if parsed.date() == datetime.now().date() and parsed < datetime.now():
            parsed = parsed + timedelta(days=1)

        return parsed

    def _get_recurrence_rules(self):
        """Get recurrence rules from user"""
        print("\nRecurrence type:")
        print("  1. Minutely")
        print("  2. Hourly")
        print("  3. Daily")
        print("  4. Weekly")
        print("  5. Monthly")

        choice = input("Choose (1-5): ").strip()

        type_map = {
            '1': 'minutely',
            '2': 'hourly',
            '3': 'daily',
            '4': 'weekly',
            '5': 'monthly'
        }

        if choice not in type_map:
            print("Invalid choice, defaulting to daily")
            recurrence_type = 'daily'
        else:
            recurrence_type = type_map[choice]

        interval = input(f"Interval (how many {recurrence_type}? default: 1): ").strip()
        interval = int(interval) if interval.isdigit() else 1

        end_date_input = input("End date (optional, format: YYYY-MM-DD): ").strip()
        end_date = None
        if end_date_input:
            try:
                end_date = date_parser.parse(end_date_input)
            except:
                print("Invalid end date, reminder will repeat indefinitely")

        return {
            'type': recurrence_type,
            'interval': interval,
            'end_date': end_date
        }

    def list_reminders(self):
        """List all active reminders"""
        reminders = self.scheduler.list_reminders(active_only=True)

        if not reminders:
            print("\nNo active reminders.")
            return

        print(f"\n=== Active Reminders ({len(reminders)}) ===\n")

        for i, reminder in enumerate(reminders, 1):
            print(f"{i}. {reminder['title']}")
            print(f"   ID: {reminder['id']}")
            print(f"   Message: {reminder['message']}")
            print(f"   Scheduled: {reminder['scheduled_time'].strftime('%Y-%m-%d %H:%M:%S')}")

            if reminder.get('recurring'):
                rec = reminder['recurring']
                print(f"   Recurring: {rec['type']} (interval: {rec.get('interval', 1)})")
                if rec.get('end_date'):
                    print(f"   Until: {rec['end_date'].strftime('%Y-%m-%d')}")

            if reminder.get('last_triggered'):
                print(f"   Last triggered: {reminder['last_triggered'].strftime('%Y-%m-%d %H:%M:%S')}")

            print()

    def delete_reminder(self, reminder_id=None):
        """Delete a reminder"""
        if not reminder_id:
            self.list_reminders()
            reminder_id = input("\nEnter reminder ID to delete: ").strip()

        reminder = self.scheduler.get_reminder(reminder_id)
        if not reminder:
            print("Reminder not found")
            return

        confirm = input(f"Delete reminder '{reminder['title']}'? (y/n): ").strip().lower()
        if confirm == 'y':
            self.scheduler.remove_reminder(reminder_id)
            print("✓ Reminder deleted")
        else:
            print("Cancelled")

    def show_logs(self):
        """Show completed alert logs"""
        logs = self.logger.get_today_logs()

        if not logs:
            print("\nNo alerts logged today.")
            return

        print(f"\n=== Today's Alert Logs ({len(logs)}) ===\n")

        for i, log in enumerate(logs, 1):
            print(f"{i}. {log['title']}")
            print(f"   Message: {log['message']}")
            print(f"   Scheduled: {log['scheduled_time']}")
            print(f"   Triggered: {log['actual_time']}")
            print()

    def run_scheduler(self):
        """Run the scheduler in foreground mode"""
        print("\n=== Starting Reminder Scheduler ===")
        print("Press Ctrl+C to stop\n")

        # Setup signal handler for graceful shutdown
        def signal_handler(sig, frame):
            print("\n\nStopping scheduler...")
            self.scheduler.stop()
            sys.exit(0)

        signal.signal(signal.SIGINT, signal_handler)

        # Show active reminders
        self.list_reminders()

        # Start scheduler
        self.scheduler.start(background=False)


def main():
    """Main entry point"""
    parser = argparse.ArgumentParser(
        description='Local Notification Scheduler - Offline reminder system',
        formatter_class=argparse.RawDescriptionHelpFormatter,
        epilog='''
Examples:
  %(prog)s add              Add a reminder interactively
  %(prog)s list             List all active reminders
  %(prog)s logs             Show today's triggered alerts
  %(prog)s run              Run the scheduler (foreground)
  %(prog)s delete <ID>      Delete a specific reminder
        '''
    )

    parser.add_argument(
        'command',
        choices=['add', 'list', 'delete', 'logs', 'run', 'test'],
        help='Command to execute'
    )

    parser.add_argument(
        'args',
        nargs='*',
        help='Additional arguments for the command'
    )

    # Quick add options
    parser.add_argument('-t', '--title', help='Reminder title')
    parser.add_argument('-m', '--message', help='Reminder message')
    parser.add_argument('-w', '--when', help='When to trigger (e.g., "in 5 minutes", "tomorrow 10am")')
    parser.add_argument('--no-sound', action='store_true', help='Disable notification sound')

    args = parser.parse_args()

    cli = ReminderCLI()

    if args.command == 'add':
        if args.title and args.message and args.when:
            # Quick add mode
            try:
                scheduled_time = cli._parse_time(args.when)
                reminder_id = cli.scheduler.add_reminder(
                    title=args.title,
                    message=args.message,
                    scheduled_time=scheduled_time,
                    sound=not args.no_sound
                )
                print(f"✓ Reminder added! (ID: {reminder_id})")
                print(f"  Scheduled for: {scheduled_time.strftime('%Y-%m-%d %H:%M:%S')}")
            except Exception as e:
                print(f"Error: {e}")
        else:
            # Interactive mode
            cli.add_reminder_interactive()

    elif args.command == 'list':
        cli.list_reminders()

    elif args.command == 'delete':
        reminder_id = args.args[0] if args.args else None
        cli.delete_reminder(reminder_id)

    elif args.command == 'logs':
        cli.show_logs()

    elif args.command == 'run':
        cli.run_scheduler()

    elif args.command == 'test':
        print("Testing notification system...")
        from notification_handler import NotificationHandler
        notifier = NotificationHandler()
        success = notifier.test_notification()
        if success:
            print("✓ Notification test successful!")
        else:
            print("✗ Notification test failed")


if __name__ == '__main__':
    main()
