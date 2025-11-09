#!/usr/bin/env python3
"""
Basic tests for the reminder scheduler
"""
import sys
from datetime import datetime, timedelta
from reminder_scheduler import ReminderScheduler
from notification_handler import NotificationHandler
from logger import AlertLogger
from storage import ReminderStorage


def test_notification_handler():
    """Test notification system"""
    print("Testing notification handler...")
    notifier = NotificationHandler()
    result = notifier.test_notification()
    if result:
        print("✓ Notification handler works")
        return True
    else:
        print("✗ Notification handler failed")
        return False


def test_storage():
    """Test storage system"""
    print("\nTesting storage system...")
    storage = ReminderStorage()

    # Create test reminder
    test_reminders = [{
        'id': 'test-123',
        'title': 'Test Reminder',
        'message': 'Test message',
        'scheduled_time': datetime.now() + timedelta(hours=1),
        'active': True,
        'created_at': datetime.now()
    }]

    # Save and load
    storage.save_reminders(test_reminders)
    loaded = storage.load_reminders()

    if len(loaded) > 0 and loaded[0]['id'] == 'test-123':
        print("✓ Storage works")
        # Cleanup
        storage.clear_all()
        return True
    else:
        print("✗ Storage failed")
        return False


def test_logger():
    """Test logging system"""
    print("\nTesting logger...")
    logger = AlertLogger()

    # Log a test alert
    logger.log_alert(
        'test-alert',
        'Test Alert',
        'Test message',
        datetime.now()
    )

    # Check if logged
    logs = logger.get_today_logs()
    if len(logs) > 0:
        print("✓ Logger works")
        return True
    else:
        print("✗ Logger failed")
        return False


def test_scheduler():
    """Test scheduler basic functionality"""
    print("\nTesting scheduler...")
    scheduler = ReminderScheduler()

    # Add a test reminder (far in future so it doesn't trigger)
    reminder_id = scheduler.add_reminder(
        title="Test Reminder",
        message="This is a test",
        scheduled_time=datetime.now() + timedelta(days=1),
        sound=False
    )

    # Check if added
    reminder = scheduler.get_reminder(reminder_id)
    if reminder and reminder['title'] == "Test Reminder":
        print("✓ Scheduler add_reminder works")

        # Test list reminders
        reminders = scheduler.list_reminders()
        if len(reminders) > 0:
            print("✓ Scheduler list_reminders works")

            # Test remove reminder
            scheduler.remove_reminder(reminder_id)
            reminder = scheduler.get_reminder(reminder_id)
            if reminder is None:
                print("✓ Scheduler remove_reminder works")
                return True
            else:
                print("✗ Scheduler remove_reminder failed")
                return False
        else:
            print("✗ Scheduler list_reminders failed")
            return False
    else:
        print("✗ Scheduler add_reminder failed")
        return False


def test_recurring_calculation():
    """Test recurring reminder calculation"""
    print("\nTesting recurring reminder logic...")
    scheduler = ReminderScheduler()

    base_time = datetime.now()

    # Create a test reminder with daily recurrence
    test_reminder = {
        'id': 'test-recurring',
        'scheduled_time': base_time,
        'recurring': {
            'type': 'daily',
            'interval': 1,
            'end_date': base_time + timedelta(days=7)
        }
    }

    # Calculate next occurrence
    next_time = scheduler._calculate_next_occurrence(test_reminder)

    if next_time and (next_time - base_time).days == 1:
        print("✓ Recurring calculation works")
        return True
    else:
        print("✗ Recurring calculation failed")
        return False


def run_all_tests():
    """Run all tests"""
    print("=" * 50)
    print("Running Local Notification Scheduler Tests")
    print("=" * 50)

    results = []

    # Run tests
    results.append(("Notification Handler", test_notification_handler()))
    results.append(("Storage System", test_storage()))
    results.append(("Logger", test_logger()))
    results.append(("Scheduler", test_scheduler()))
    results.append(("Recurring Logic", test_recurring_calculation()))

    # Summary
    print("\n" + "=" * 50)
    print("Test Summary")
    print("=" * 50)

    passed = 0
    failed = 0

    for name, result in results:
        status = "PASS" if result else "FAIL"
        symbol = "✓" if result else "✗"
        print(f"{symbol} {name}: {status}")

        if result:
            passed += 1
        else:
            failed += 1

    print("\n" + "-" * 50)
    print(f"Total: {len(results)} | Passed: {passed} | Failed: {failed}")
    print("-" * 50)

    return failed == 0


if __name__ == '__main__':
    success = run_all_tests()
    sys.exit(0 if success else 1)
