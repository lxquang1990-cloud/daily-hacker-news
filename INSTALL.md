# Daily Hacker News Automation - Installation Guide

## Quick Start

```bash
# 1. Extract
unzip daily-hacker-news-export.zip
cd daily-hacker-news

# 2. Install dependencies
pip install -r requirements.txt

# 3. Configure
cp .env.example .env
# Edit .env with your Facebook credentials

# 4. Test
python test.py

# 5. Run manually
python main.py

# 6. Setup auto-run (systemd)
chmod +x install-systemd.sh
sudo ./install-systemd.sh
```

## Configuration

Edit `.env` file:

```bash
# Required
FACEBOOK_PAGE_ID=your_page_id
FACEBOOK_USER_TOKEN=your_user_access_token

# Optional
TRANSLATION_SERVICE=google_free
DATABASE_PATH=data/posts.db
LOG_DIR=logs
```

## Facebook Token Setup

1. Go to: https://developers.facebook.com/tools/explorer/
2. Select your app
3. Get User Access Token with permissions:
   - `pages_manage_posts`
   - `pages_read_engagement`
4. Copy token to `.env`

## Systemd Timer (Recommended)

Automatically runs at 8:00 AM and 1:00 PM daily:

```bash
sudo ./install-systemd.sh
```

Check status:
```bash
sudo systemctl status hacker-news.timer
systemctl list-timers hacker-news.timer
```

## Crontab Alternative

```bash
crontab -e
```

Add:
```
0 8,13 * * * cd /path/to/daily-hacker-news && python main.py
```

## Files Overview

| File | Purpose |
|------|---------|
| `main.py` | Main automation script |
| `rss_fetcher.py` | Fetch articles from Hacker News |
| `translator.py` | Translate EN → VI (Google Free API) |
| `facebook_poster.py` | Post to Facebook |
| `database.py` | SQLite tracking |
| `config.py` | Configuration loader |
| `test.py` | Test all modules |

## Troubleshooting

**Translation not working:**
- Check internet connection
- Google Free API might rate-limit; script auto-retries

**Facebook post failed:**
- Verify token has `publish_posts` permission
- Check token expiration (get new token if needed)

**Duplicate posts:**
- Database (`data/posts.db`) tracks posted articles
- Delete DB to reset tracking (not recommended)

## License

MIT License - Free to use and modify.