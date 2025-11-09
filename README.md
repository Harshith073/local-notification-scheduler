# Local Notification Scheduler

A simple yet powerful offline reminder and notification system that allows users to schedule custom alerts for tasks or events. Perfect for productivity-focused users who want local reminders without syncing to online calendars.

## Features

- **One-time and Recurring Reminders**: Schedule reminders that trigger once or repeat on a schedule
- **Sound & Visual Notifications**: Desktop pop-up notifications with optional sound alerts
- **Background Operation**: Runs silently in the background as a daemon
- **Activity Logging**: Keeps track of all completed alerts for review
- **Clean CLI Interface**: Simple, intuitive command-line interface
- **Multiple Recurrence Options**: Minutely, hourly, daily, weekly, and monthly recurring reminders
- **Flexible Time Parsing**: Natural language time input ("in 5 minutes", "tomorrow at 10am")
- **Cross-Platform**: Works on Linux, macOS, and Windows
- **Lightweight**: Built with Python's `sched` and `plyer` libraries

## Installation

### Prerequisites

- Python 3.7 or higher
- pip package manager

### Setup

1. Clone the repository:
```bash
git clone <repository-url>
cd local-notification-scheduler
```

2. Install dependencies:
```bash
pip install -r requirements.txt
```

3. Make scripts executable (Linux/macOS):
```bash
chmod +x main.py daemon.py
```

## Usage

### Quick Start

1. **Test notifications**:
```bash
python main.py test
```

2. **Add a reminder** (interactive mode):
```bash
python main.py add
```

3. **List all reminders**:
```bash
python main.py list
```

4. **Run the scheduler** (foreground):
```bash
python main.py run
```

### Command Reference

#### Add Reminders

**Interactive mode**:
```bash
python main.py add
```

**Quick add mode**:
```bash
python main.py add -t "Meeting" -m "Team standup" -w "tomorrow 10am"
python main.py add -t "Break" -m "Take a 5 minute break" -w "in 30 minutes"
python main.py add -t "Drink water" -m "Stay hydrated!" -w "in 1 hour" --no-sound
```

**Time format examples**:
- Absolute: `2025-11-09 14:30`, `tomorrow 10am`
- Relative: `in 5 minutes`, `in 2 hours`, `in 1 day`

#### List Reminders

```bash
python main.py list
```

Shows all active reminders with their details, including:
- ID, title, and message
- Scheduled time
- Recurrence pattern (if applicable)
- Last triggered time

#### Delete Reminders

```bash
python main.py delete <reminder-id>
```

Or run without ID for interactive selection:
```bash
python main.py delete
```

#### View Logs

```bash
python main.py logs
```

Shows all alerts that were triggered today.

#### Run Scheduler

**Foreground mode** (blocks terminal):
```bash
python main.py run
```

**Background daemon** (Linux/macOS):
```bash
python daemon.py start    # Start daemon
python daemon.py status   # Check status
python daemon.py stop     # Stop daemon
python daemon.py restart  # Restart daemon
```

**Note**: On Windows, you can use `pythonw main.py run` to run without a console window, or use task scheduler for background operation.

## Recurring Reminders

When adding a reminder in interactive mode, you can set up recurring patterns:

1. **Minutely**: Every N minutes (useful for frequent breaks)
2. **Hourly**: Every N hours (e.g., hourly hydration reminders)
3. **Daily**: Every N days (e.g., daily standup meetings)
4. **Weekly**: Every N weeks (e.g., weekly review)
5. **Monthly**: Every N months (e.g., monthly reports)

You can optionally set an end date for recurring reminders.

### Examples

**Daily reminder at 9 AM**:
- Scheduled time: `tomorrow 9am`
- Recurring: Yes
- Type: Daily
- Interval: 1

**Every 30 minutes during work hours** (set end date to end of day):
- Scheduled time: `in 30 minutes`
- Recurring: Yes
- Type: Minutely
- Interval: 30
- End date: `2025-11-09 18:00`

**Weekly team meeting**:
- Scheduled time: `next Monday 10am`
- Recurring: Yes
- Type: Weekly
- Interval: 1

## Architecture

The system consists of several modular components:

- **main.py**: CLI interface and user interaction
- **reminder_scheduler.py**: Core scheduling logic using Python's `sched` library
- **notification_handler.py**: Desktop notifications using `plyer`
- **storage.py**: JSON-based persistence for reminders
- **logger.py**: Activity logging for completed alerts
- **daemon.py**: Background service daemon (Unix/Linux)
- **config.py**: Configuration settings

### Data Storage

All data is stored locally in the `data/` directory:
- `data/reminders.json`: Active and completed reminders
- `data/logs/alerts_YYYYMMDD.json`: Daily alert logs
- `data/logs/scheduler.log`: System logs

## Configuration

Edit `config.py` to customize:

- `DEFAULT_NOTIFICATION_TITLE`: Default notification title
- `DEFAULT_SOUND`: Enable/disable sound by default
- `NOTIFICATION_TIMEOUT`: How long notifications display (seconds)
- `CHECK_INTERVAL`: Scheduler check frequency (seconds)

## Platform-Specific Notes

### Linux
- Uses PulseAudio (`paplay`) for sound, with fallback to `beep`
- Notifications via D-Bus (requires notification daemon like `dunst` or desktop environment)
- Daemon support built-in

### macOS
- Uses `afplay` for sound
- Native notification center support
- Daemon support built-in

### Windows
- Uses `winsound` for beeps
- Native Windows notifications
- For background operation, use Task Scheduler or `pythonw` instead of daemon

## Troubleshooting

### Notifications not appearing

1. Check if notification system is working:
```bash
python main.py test
```

2. Ensure your desktop environment supports notifications
   - Linux: Install a notification daemon (e.g., `dunst`)
   - macOS/Windows: Should work out of the box

### Sound not playing

- Linux: Install PulseAudio (`pulseaudio`) or enable system beep
- macOS: Check system sound settings
- Windows: Should work via `winsound` module

### Daemon not starting (Linux/macOS)

- Check if already running: `python daemon.py status`
- Ensure proper permissions: `chmod +x daemon.py`
- Check logs: `cat data/logs/scheduler.log`

### Missed reminders

- Ensure scheduler is running continuously
- Use daemon mode for background operation
- Check system sleep/hibernate settings

## Examples

### Personal Productivity Setup

```bash
# Morning routine
python main.py add -t "Morning Standup" -m "Daily team meeting" -w "tomorrow 9am"
# (Set as daily recurring during interactive setup)

# Hydration reminders every 2 hours
python main.py add -t "Drink Water" -m "Time to hydrate!" -w "in 2 hours"
# (Set as hourly with interval 2 during interactive setup)

# Pomodoro-style work breaks (25 min work + 5 min break)
python main.py add -t "Take a Break" -m "5 minute break time!" -w "in 25 minutes"
# (Set as minutely with interval 30 during interactive setup)

# End of day reminder
python main.py add -t "Wrap Up" -m "Review your work and plan tomorrow" -w "today 5pm"
# (Set as daily recurring)
```

### Start the scheduler
```bash
# Run in background
python daemon.py start

# Check it's running
python daemon.py status

# View active reminders
python main.py list

# View today's triggered alerts
python main.py logs
```

## Contributing

Contributions are welcome! Please feel free to submit a Pull Request.

## License

This project is open source and available under the MIT License.

## Acknowledgments

- Built with [plyer](https://github.com/kivy/plyer) for cross-platform notifications
- Uses Python's built-in `sched` library for scheduling
- Time parsing powered by [python-dateutil](https://github.com/dateutil/dateutil)
