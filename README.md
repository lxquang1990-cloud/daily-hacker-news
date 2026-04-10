# 🚀 Daily Hacker News Automation

[![Python 3.8+](https://img.shields.io/badge/python-3.8+-blue.svg)](https://www.python.org/downloads/)
[![License: MIT](https://img.shields.io/badge/License-MIT-yellow.svg)](https://opensource.org/licenses/MIT)

Tự động lấy bài viết từ [The Hacker News](https://thehackernews.com/), dịch sang **Tiếng Việt**, và đăng lên **Facebook Page** hàng ngày.

![Demo](https://img.shields.io/badge/demo-10%20posts%20success-success)

## ✨ Tính năng

- 📰 **Tự động fetch RSS** từ The Hacker News
- 🔄 **Dịch miễn phí** sang Tiếng Việt (Google Translate API)
- 📱 **Đăng Facebook** tự động với retry logic
- 🗄️ **SQLite tracking** - tránh đăng trùng bài
- 📊 **JSON logging** - theo dõi chi tiết mỗi lần chạy
- ⏰ **Systemd timer** - chạy 8:00 AM & 1:00 PM hàng ngày

## 🚀 Nhanh chóng

```bash
# 1. Clone repo
git clone https://github.com/lxquang/daily-hacker-news.git
cd daily-hacker-news

# 2. Cài đặt
pip install -r requirements.txt

# 3. Cấu hình
cp .env.example .env
# Sửa .env với token Facebook của bạn

# 4. Chạy thử
python test.py
python main.py
```

## 📋 Yêu cầu

- Python 3.8+
- Facebook Page Access Token
- Internet connection (cho translation)

## ⚙️ Cấu hình

Tạo file `.env`:

```bash
# Facebook (bắt buộc)
FACEBOOK_PAGE_ID=your_page_id
FACEBOOK_USER_TOKEN=your_user_token

# Translation (tùy chọn, mặc định: google_free)
TRANSLATION_SERVICE=google_free

# Paths (tùy chọn)
DATABASE_PATH=data/posts.db
LOG_DIR=logs
```

### 🔑 Lấy Facebook Token

1. Vào [Facebook Developer Tools](https://developers.facebook.com/tools/explorer/)
2. Chọn app của bạn
3. Lấy User Access Token với quyền:
   - `pages_manage_posts`
   - `pages_read_engagement`
4. Copy token vào `.env`

## 🕐 Lên lịch tự động

### Systemd Timer (Khuyến nghị)

```bash
chmod +x install-systemd.sh
sudo ./install-systemd.sh
```

Kiểm tra:
```bash
sudo systemctl status hacker-news.timer
systemctl list-timers hacker-news.timer
```

### Crontab

```bash
crontab -e
```

Thêm:
```
0 8,13 * * * cd /path/to/daily-hacker-news && python main.py
```

## 📁 Cấu trúc

```
daily-hacker-news/
├── main.py              # Script chính
├── config.py            # Cấu hình
├── rss_fetcher.py       # Fetch RSS
├── translator.py        # Dịch miễn phí
├── facebook_poster.py   # Đăng Facebook
├── database.py          # SQLite tracking
├── test.py              # Test module
├── requirements.txt     # Dependencies
├── .env.example         # Template
├── README.md            # Tài liệu
├── INSTALL.md           # Hướng dẫn chi tiết
├── systemd/             # Systemd files
│   ├── hacker-news.service
│   └── hacker-news.timer
└── install-systemd.sh   # Install script
```

## 🧪 Testing

```bash
python test.py
```

Kiểm tra:
- ✅ Dịch thuật (EN → VI)
- ✅ Fetch RSS
- ✅ Facebook token
- ✅ Full flow (dry run)

## 📝 Log Format

```json
{
  "start_time": "2026-04-10T14:14:15",
  "success": 10,
  "failed": 0,
  "articles": [...]
}
```

## 🔧 Troubleshooting

| Vấn đề | Giải pháp |
|--------|-----------|
| Dịch không hoạt động | Kiểm tra kết nối mạng |
| Facebook lỗi | Token hết hạn / thiếu quyền |
| Đăng trùng bài | Xóa `data/posts.db` để reset |

## 📄 License

MIT License - Xem [LICENSE](LICENSE) để biết thêm.

## 🙏 Credits

- [The Hacker News](https://thehackernews.com/) - Nguồn tin
- Google Translate API (miễn phí) - Dịch thuật

---

⭐ Star nếu thấy hữu ích!