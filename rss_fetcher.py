#!/usr/bin/env python3
"""
RSS Fetcher module - Lấy bài viết từ The Hacker News
"""
import requests
import xml.etree.ElementTree as ET
from html import unescape
import re
from typing import List, Dict
from config import RSS_FEED_URL, ARTICLES_PER_RUN


class RSSFetcher:
    def __init__(self):
        self.feed_url = RSS_FEED_URL
        self.session = requests.Session()
        self.session.headers.update({
            "User-Agent": "Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/120.0.0.0 Safari/537.36",
            "Accept": "application/rss+xml, application/xml, text/xml, */*"
        })
    
    def clean_html(self, text: str) -> str:
        """Loại bỏ HTML tags và unescape entities"""
        if not text:
            return ""
        # Remove HTML tags
        text = re.sub(r'<[^\u003e]+>', ' ', text)
        # Unescape HTML entities
        text = unescape(text)
        # Normalize whitespace
        text = re.sub(r'\s+', ' ', text).strip()
        return text
    
    def parse_date(self, pub_date: str) -> str:
        """Parse và format ngày tháng"""
        if not pub_date:
            return ""
        # Giữ nguyên format gốc hoặc parse sang ISO
        return pub_date.strip()
    
    def fetch_feed(self) -> str:
        """Fetch RSS feed từ URL"""
        try:
            response = self.session.get(self.feed_url, timeout=15)
            response.raise_for_status()
            return response.text
        except requests.exceptions.RequestException as e:
            raise Exception(f"Failed to fetch RSS: {e}")
    
    def parse_articles(self, xml_content: str) -> List[Dict]:
        """Parse XML và trích xuất articles"""
        try:
            root = ET.fromstring(xml_content)
            
            # Handle both RSS 2.0 and Atom formats
            # Try RSS 2.0 first
            channel = root.find('channel')
            if channel is not None:
                items = channel.findall('item')
            else:
                # Atom format
                items = root.findall('.//{http://www.w3.org/2005/Atom}entry')
            
            articles = []
            for item in items[:ARTICLES_PER_RUN * 2]:  # Lấy nhiều hơn để filter
                article = self._parse_item(item)
                if article:
                    articles.append(article)
                
                if len(articles) >= ARTICLES_PER_RUN:
                    break
            
            return articles[:ARTICLES_PER_RUN]
            
        except ET.ParseError as e:
            raise Exception(f"Failed to parse RSS XML: {e}")
    
    def _parse_item(self, item) -> Dict:
        """Parse một RSS item thành dict"""
        try:
            # RSS 2.0 format
            title = item.find('title')
            link = item.find('link')
            description = item.find('description')
            pub_date = item.find('pubDate')
            
            # Atom format fallback
            if title is None:
                title = item.find('{http://www.w3.org/2005/Atom}title')
            if link is None:
                link_el = item.find('{http://www.w3.org/2005/Atom}link')
                link = link_el.get('href') if link_el is not None else None
            else:
                link = link.text
            if description is None:
                description = item.find('{http://www.w3.org/2005/Atom}summary')
                if description is None:
                    description = item.find('{http://www.w3.org/2005/Atom}content')
            if pub_date is None:
                pub_date = item.find('{http://www.w3.org/2005/Atom}published')
            
            title_text = self.clean_html(title.text) if title is not None else ""
            link_text = (link.text if hasattr(link, 'text') else str(link)) if link else ""
            desc_text = self.clean_html(description.text) if description is not None else ""
            pub_date_text = self.parse_date(pub_date.text) if pub_date is not None else ""
            
            if not title_text or not link_text:
                return None
            
            return {
                'title_en': title_text,
                'link': link_text,
                'summary_en': desc_text,
                'published': pub_date_text,
                'source': 'The Hacker News'
            }
            
        except Exception as e:
            print(f"   ⚠️  Lỗi parse item: {e}")
            return None
    
    def get_latest_articles(self) -> List[Dict]:
        """Lấy danh sách bài viết mới nhất"""
        print("📰 Đang lấy bài viết từ RSS...")
        xml_content = self.fetch_feed()
        articles = self.parse_articles(xml_content)
        print(f"   ✅ Lấy được {len(articles)} bài viết")
        return articles


# Hardcoded fallback articles nếu RSS fail
FALLBACK_ARTICLES = [
    {
        "title_en": "Fortinet Patches Actively Exploited CVE-2026-35616 in FortiClient EMS",
        "link": "https://thehackernews.com/2026/04/fortinet-patches-actively-exploited-cve.html",
        "summary_en": "Fortinet phát hành bản vá khẩn cấp cho lỗ hổng nghiêm trọng CVE-2026-35616 trong FortiClient EMS — cho phép bypass xác thực API và leo thang đặc quyền. Đang bị khai thác thực tế.",
        "published": "Wed, 08 Apr 2026",
        "source": "The Hacker News"
    },
    {
        "title_en": "New Chrome Zero-Day CVE-2026-5281 Under Active Exploitation",
        "link": "https://thehackernews.com/2026/04/new-chrome-zero-day-cve-2026-5281-under.html",
        "summary_en": "Google phát hành bản cập nhật Chrome vá 21 lỗ hổng, bao gồm zero-day CVE-2026-5281. Đây là zero-day thứ tư được vá trên Chrome năm 2026.",
        "published": "Wed, 08 Apr 2026",
        "source": "The Hacker News"
    },
]