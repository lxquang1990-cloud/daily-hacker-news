#!/bin/bash
# Install systemd timer for Daily Hacker News Automation

set -e

echo "Installing Hacker News Automation systemd timer..."

# Copy service files
sudo cp systemd/hacker-news.service /etc/systemd/system/
sudo cp systemd/hacker-news.timer /etc/systemd/system/

# Reload systemd
sudo systemctl daemon-reload

# Enable and start timer
sudo systemctl enable hacker-news.timer
sudo systemctl start hacker-news.timer

echo "✅ Installation complete!"
echo ""
echo "Status:"
sudo systemctl status hacker-news.timer --no-pager
echo ""
echo "Next runs:"
systemctl list-timers hacker-news.timer --no-pager