#!/bin/bash
# Wrapper script để chạy Daily Hacker News Automation

cd /home/snail/.openclaw/workspace/daily-hacker-news
source .venv/bin/activate 2>/dev/null || true
python main.py