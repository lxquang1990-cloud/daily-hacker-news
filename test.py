#!/usr/bin/env python3
"""
Test script - Kiểm tra các module trước khi chạy chính thức
"""
import os
from config import FACEBOOK_PAGE_ID, FACEBOOK_USER_TOKEN
from translator import ArticleTranslator
from rss_fetcher import RSSFetcher
from facebook_poster import FacebookPoster

def test_translation():
    """Test dịch thuật"""
    print("\n" + "="*50)
    print("TEST 1: Translation")
    print("="*50)
    
    translator = ArticleTranslator()
    
    test_texts = [
        "New Chrome Zero-Day Under Active Exploitation",
        "Fortinet patches critical vulnerability in VPN software",
    ]
    
    for text in test_texts:
        print(f"\nEN: {text}")
        result = translator.translate_text(text)
        print(f"VI: {result}")
    
    print("\n✅ Translation test complete")


def test_rss_fetch():
    """Test RSS fetch"""
    print("\n" + "="*50)
    print("TEST 2: RSS Fetch")
    print("="*50)
    
    fetcher = RSSFetcher()
    
    try:
        articles = fetcher.get_latest_articles()
        print(f"\n✅ Fetch thành công: {len(articles)} bài")
        
        if articles:
            print(f"\nBài đầu tiên:")
            print(f"  Title: {articles[0]['title_en'][:60]}...")
            print(f"  Link: {articles[0]['link'][:60]}...")
    except Exception as e:
        print(f"\n❌ Lỗi: {e}")


def test_facebook_token():
    """Test Facebook token"""
    print("\n" + "="*50)
    print("TEST 3: Facebook Token")
    print("="*50)
    
    if not FACEBOOK_PAGE_ID or not FACEBOOK_USER_TOKEN:
        print("\n❌ Thiếu thông tin Facebook trong .env")
        return
    
    try:
        poster = FacebookPoster()
        print(f"\n✅ Token OK - Page ID: {FACEBOOK_PAGE_ID}")
        print(f"   Sẵn sàng đăng bài!")
    except Exception as e:
        print(f"\n❌ Lỗi: {e}")


def test_full_flow():
    """Test luồng đầy đủ (không đăng thật)"""
    print("\n" + "="*50)
    print("TEST 4: Full Flow (Dry Run)")
    print("="*50)
    
    from database import PostDatabase
    
    fetcher = RSSFetcher()
    translator = ArticleTranslator()
    
    print("\n1. Fetch articles...")
    articles = fetcher.get_latest_articles()
    
    if not articles:
        print("   ❌ Không lấy được bài")
        return
    
    print(f"   ✅ {len(articles)} bài")
    
    print("\n2. Translate first article...")
    article = articles[0]
    translated = translator.translate_article(article)
    
    print(f"   EN Title: {translated['title_en']}")
    print(f"   VI Title: {translated['title_vn']}")
    print(f"   VI Summary: {translated['summary_vn'][:100]}...")
    
    print("\n3. Format post...")
    poster = FacebookPoster()
    post_content = poster.format_post(translated)
    print(f"   Post preview:\n{'-'*40}")
    print(post_content[:300] + "...")
    print("-"*40)
    
    print("\n✅ Full flow test complete")


def main():
    """Run all tests"""
    print("╔" + "="*50 + "╗")
    print("║" + " "*15 + "DAILY HACKER NEWS TEST" + " "*14 + "║")
    print("╚" + "="*50 + "╝")
    
    try:
        test_translation()
    except Exception as e:
        print(f"\n❌ Translation test failed: {e}")
    
    try:
        test_rss_fetch()
    except Exception as e:
        print(f"\n❌ RSS test failed: {e}")
    
    try:
        test_facebook_token()
    except Exception as e:
        print(f"\n❌ Facebook test failed: {e}")
    
    try:
        test_full_flow()
    except Exception as e:
        print(f"\n❌ Full flow test failed: {e}")
    
    print("\n" + "="*50)
    print("Testing complete!")
    print("="*50)


if __name__ == "__main__":
    main()