"""
Notification handler using plyer for cross-platform notifications
"""
from plyer import notification
import os
import platform
from config import DEFAULT_NOTIFICATION_TITLE, DEFAULT_SOUND, NOTIFICATION_TIMEOUT


class NotificationHandler:
    """Handles displaying notifications with sound and text pop-ups"""

    def __init__(self, enable_sound=DEFAULT_SOUND):
        self.enable_sound = enable_sound

    def send_notification(self, title, message, timeout=NOTIFICATION_TIMEOUT):
        """
        Send a desktop notification

        Args:
            title: Notification title
            message: Notification message
            timeout: How long to display notification (seconds)
        """
        try:
            notification.notify(
                title=title or DEFAULT_NOTIFICATION_TITLE,
                message=message,
                timeout=timeout,
                app_name="Local Reminder Scheduler"
            )

            # Play sound if enabled
            if self.enable_sound:
                self.play_sound()

            return True
        except Exception as e:
            print(f"Error sending notification: {e}")
            return False

    def play_sound(self):
        """Play notification sound (cross-platform)"""
        try:
            system = platform.system()

            if system == "Linux":
                # Try paplay first (PulseAudio), then fall back to beep
                os.system('paplay /usr/share/sounds/freedesktop/stereo/message.oga 2>/dev/null || beep 2>/dev/null || echo -e "\a"')
            elif system == "Darwin":  # macOS
                os.system('afplay /System/Library/Sounds/Glass.aiff 2>/dev/null || echo -e "\a"')
            elif system == "Windows":
                # Windows beep
                import winsound
                winsound.MessageBeep(winsound.MB_ICONASTERISK)
            else:
                # Fallback: terminal bell
                print('\a')
        except Exception as e:
            # Fallback to terminal bell
            print('\a')

    def test_notification(self):
        """Test notification with a sample message"""
        return self.send_notification(
            "Test Notification",
            "If you can see this, notifications are working correctly!"
        )
