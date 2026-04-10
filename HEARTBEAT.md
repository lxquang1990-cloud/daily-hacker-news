# Daily Hacker News Automation Cron Jobs

## Morning Batch
- Time: 8:00 AM daily
- Job ID: HN-Morning  
- Command: python /home/snail/.openclaw/workspace/daily-hacker-news/main.py

## Afternoon Batch
- Time: 1:00 PM daily
- Job ID: HN-Afternoon
- Command: python /home/snail/.openclaw/workspace/daily-hacker-news/main.py

## Manual Run
```bash
cd /home/snail/.openclaw/workspace/daily-hacker-news
python main.py
```