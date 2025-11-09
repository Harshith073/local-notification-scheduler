#!/usr/bin/env python3
"""
Background daemon for running the reminder scheduler
"""
import os
import sys
import time
import signal
import atexit
from pathlib import Path
from reminder_scheduler import ReminderScheduler


class Daemon:
    """A generic daemon class for Unix/Linux systems"""

    def __init__(self, pidfile):
        self.pidfile = pidfile

    def daemonize(self):
        """Daemonize the process using double-fork method"""
        try:
            # First fork
            pid = os.fork()
            if pid > 0:
                sys.exit(0)
        except OSError as e:
            sys.stderr.write(f"Fork #1 failed: {e}\n")
            sys.exit(1)

        # Decouple from parent environment
        os.chdir('/')
        os.setsid()
        os.umask(0)

        # Second fork
        try:
            pid = os.fork()
            if pid > 0:
                sys.exit(0)
        except OSError as e:
            sys.stderr.write(f"Fork #2 failed: {e}\n")
            sys.exit(1)

        # Redirect standard file descriptors
        sys.stdout.flush()
        sys.stderr.flush()

        # Write PID file
        atexit.register(self.delpid)
        pid = str(os.getpid())
        with open(self.pidfile, 'w+') as f:
            f.write(f"{pid}\n")

    def delpid(self):
        """Remove PID file"""
        try:
            os.remove(self.pidfile)
        except:
            pass

    def start(self):
        """Start the daemon"""
        # Check for a pidfile to see if the daemon is already running
        try:
            with open(self.pidfile, 'r') as pf:
                pid = int(pf.read().strip())
        except IOError:
            pid = None

        if pid:
            try:
                os.kill(pid, 0)
                message = f"Daemon already running (PID: {pid})\n"
                sys.stderr.write(message)
                sys.exit(1)
            except OSError:
                # PID file exists but process is dead
                self.delpid()

        # Start the daemon
        self.daemonize()
        self.run()

    def stop(self):
        """Stop the daemon"""
        # Get the pid from the pidfile
        try:
            with open(self.pidfile, 'r') as pf:
                pid = int(pf.read().strip())
        except IOError:
            pid = None

        if not pid:
            message = "Daemon not running (no PID file found)\n"
            sys.stderr.write(message)
            return

        # Try killing the daemon process
        try:
            os.kill(pid, signal.SIGTERM)
            time.sleep(1)
            # Check if still running
            try:
                os.kill(pid, 0)
                # Still running, force kill
                os.kill(pid, signal.SIGKILL)
            except OSError:
                pass
            self.delpid()
            print(f"Daemon stopped (PID: {pid})")
        except OSError as e:
            if 'No such process' in str(e):
                self.delpid()
                sys.stderr.write("Daemon was not running (stale PID file removed)\n")
            else:
                sys.stderr.write(f"Error stopping daemon: {e}\n")
                sys.exit(1)

    def restart(self):
        """Restart the daemon"""
        self.stop()
        time.sleep(1)
        self.start()

    def status(self):
        """Check daemon status"""
        try:
            with open(self.pidfile, 'r') as pf:
                pid = int(pf.read().strip())
        except IOError:
            print("Daemon is not running")
            return

        try:
            os.kill(pid, 0)
            print(f"Daemon is running (PID: {pid})")
        except OSError:
            print("Daemon is not running (stale PID file)")

    def run(self):
        """Override this method in subclass"""
        pass


class ReminderDaemon(Daemon):
    """Daemon for the reminder scheduler"""

    def run(self):
        """Run the reminder scheduler"""
        scheduler = ReminderScheduler()

        # Setup signal handlers
        def shutdown(signum, frame):
            scheduler.stop()
            sys.exit(0)

        signal.signal(signal.SIGTERM, shutdown)
        signal.signal(signal.SIGINT, shutdown)

        # Start scheduler
        scheduler.start(background=False)


def main():
    """Main entry point for daemon control"""
    pidfile = Path(__file__).parent / "data" / "scheduler.pid"
    daemon = ReminderDaemon(str(pidfile))

    if len(sys.argv) >= 2:
        command = sys.argv[1]

        if command == 'start':
            print("Starting reminder scheduler daemon...")
            daemon.start()
        elif command == 'stop':
            print("Stopping reminder scheduler daemon...")
            daemon.stop()
        elif command == 'restart':
            print("Restarting reminder scheduler daemon...")
            daemon.restart()
        elif command == 'status':
            daemon.status()
        else:
            print(f"Unknown command: {command}")
            print("Usage: daemon.py {start|stop|restart|status}")
            sys.exit(1)
    else:
        print("Usage: daemon.py {start|stop|restart|status}")
        sys.exit(1)


if __name__ == '__main__':
    main()
