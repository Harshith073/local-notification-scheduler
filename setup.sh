#!/bin/bash
# Setup script for Local Notification Scheduler

echo "Setting up Local Notification Scheduler..."
echo

# Check Python version
python_version=$(python3 --version 2>&1 | awk '{print $2}')
echo "Python version: $python_version"

# Check if pip is installed
if ! command -v pip3 &> /dev/null; then
    echo "Error: pip3 is not installed"
    echo "Please install pip3 and try again"
    exit 1
fi

# Install dependencies
echo
echo "Installing dependencies..."
pip3 install -r requirements.txt

# Make scripts executable
echo
echo "Making scripts executable..."
chmod +x main.py daemon.py examples.py test_scheduler.py

# Create data directory if not exists
mkdir -p data/logs

echo
echo "✓ Setup complete!"
echo
echo "Quick start:"
echo "  1. Test notifications:  python3 main.py test"
echo "  2. Add a reminder:      python3 main.py add"
echo "  3. Run scheduler:       python3 main.py run"
echo "  4. Start daemon:        python3 daemon.py start"
echo
echo "For more information, see README.md"
