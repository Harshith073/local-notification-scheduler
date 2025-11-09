#!/usr/bin/env python3
"""
Example usage of the Local Notification Scheduler
"""
from datetime import datetime, timedelta
from reminder_scheduler import ReminderScheduler


def example_one_time_reminder():
    """Example: Add a one-time reminder"""
    scheduler = ReminderScheduler()

    # Add a reminder for 5 minutes from now
    reminder_id = scheduler.add_reminder(
        title="Quick Reminder",
        message="This is a one-time reminder!",
        scheduled_time=datetime.now() + timedelta(minutes=5),
        sound=True
    )

    print(f"Added one-time reminder (ID: {reminder_id})")
    print("Reminder will trigger in 5 minutes")


def example_daily_reminder():
    """Example: Add a daily recurring reminder"""
    scheduler = ReminderScheduler()

    # Daily reminder at 9 AM
    tomorrow_9am = datetime.now().replace(hour=9, minute=0, second=0, microsecond=0)
    if tomorrow_9am < datetime.now():
        tomorrow_9am += timedelta(days=1)

    reminder_id = scheduler.add_reminder(
        title="Daily Standup",
        message="Time for the daily team meeting!",
        scheduled_time=tomorrow_9am,
        recurring={
            'type': 'daily',
            'interval': 1,
            'end_date': None  # No end date - repeats indefinitely
        },
        sound=True
    )

    print(f"Added daily reminder (ID: {reminder_id})")
    print(f"First occurrence: {tomorrow_9am}")


def example_hourly_reminder():
    """Example: Add an hourly reminder"""
    scheduler = ReminderScheduler()

    # Reminder every 2 hours
    reminder_id = scheduler.add_reminder(
        title="Hydration Reminder",
        message="Time to drink some water! 💧",
        scheduled_time=datetime.now() + timedelta(hours=2),
        recurring={
            'type': 'hourly',
            'interval': 2,
            'end_date': datetime.now() + timedelta(days=1)  # Ends tomorrow
        },
        sound=True
    )

    print(f"Added hourly reminder (ID: {reminder_id})")
    print("Will repeat every 2 hours for 24 hours")


def example_pomodoro_timer():
    """Example: Pomodoro-style work/break timer"""
    scheduler = ReminderScheduler()

    # 25-minute work sessions with 5-minute breaks
    # Work reminder
    work_id = scheduler.add_reminder(
        title="Pomodoro Work Session",
        message="Start your 25-minute focused work session!",
        scheduled_time=datetime.now() + timedelta(minutes=1),
        recurring={
            'type': 'minutely',
            'interval': 30,  # Every 30 minutes (25 work + 5 break)
            'end_date': datetime.now() + timedelta(hours=4)
        },
        sound=True
    )

    # Break reminder (starts 25 minutes from now)
    break_id = scheduler.add_reminder(
        title="Pomodoro Break",
        message="Take a 5-minute break!",
        scheduled_time=datetime.now() + timedelta(minutes=26),
        recurring={
            'type': 'minutely',
            'interval': 30,
            'end_date': datetime.now() + timedelta(hours=4)
        },
        sound=True
    )

    print(f"Added Pomodoro work reminder (ID: {work_id})")
    print(f"Added Pomodoro break reminder (ID: {break_id})")
    print("Pomodoro cycle will run for 4 hours")


def example_weekly_reminder():
    """Example: Weekly reminder"""
    scheduler = ReminderScheduler()

    # Weekly reminder every Monday at 10 AM
    next_monday = datetime.now() + timedelta(days=(7 - datetime.now().weekday()))
    next_monday = next_monday.replace(hour=10, minute=0, second=0, microsecond=0)

    reminder_id = scheduler.add_reminder(
        title="Weekly Team Meeting",
        message="Time for the weekly sync!",
        scheduled_time=next_monday,
        recurring={
            'type': 'weekly',
            'interval': 1,
            'end_date': None
        },
        sound=True
    )

    print(f"Added weekly reminder (ID: {reminder_id})")
    print(f"First occurrence: {next_monday}")


def list_all_reminders():
    """Example: List all active reminders"""
    scheduler = ReminderScheduler()
    reminders = scheduler.list_reminders()

    print(f"\n=== Active Reminders ({len(reminders)}) ===\n")

    for reminder in reminders:
        print(f"Title: {reminder['title']}")
        print(f"Message: {reminder['message']}")
        print(f"Scheduled: {reminder['scheduled_time']}")
        if reminder.get('recurring'):
            print(f"Recurring: {reminder['recurring']['type']}")
        print(f"ID: {reminder['id']}")
        print("-" * 40)


if __name__ == '__main__':
    print("Local Notification Scheduler - Examples\n")
    print("Choose an example to run:")
    print("1. One-time reminder (5 minutes)")
    print("2. Daily reminder (9 AM)")
    print("3. Hourly reminder (every 2 hours)")
    print("4. Pomodoro timer (25 min work + 5 min break)")
    print("5. Weekly reminder (Mondays at 10 AM)")
    print("6. List all active reminders")
    print()

    choice = input("Enter choice (1-6): ").strip()

    if choice == '1':
        example_one_time_reminder()
    elif choice == '2':
        example_daily_reminder()
    elif choice == '3':
        example_hourly_reminder()
    elif choice == '4':
        example_pomodoro_timer()
    elif choice == '5':
        example_weekly_reminder()
    elif choice == '6':
        list_all_reminders()
    else:
        print("Invalid choice")

    print("\nTo run the scheduler, execute:")
    print("  python main.py run")
    print("\nOr start as daemon:")
    print("  python daemon.py start")
