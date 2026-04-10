#!/usr/bin/env python3
"""
╔════════════════════════════════════════════════════════════════╗
║   DAILY HACKER NEWS AUTOMATION                                 ║
║   Tự động lấy bài từ The Hacker News → Dịch → Đăng Facebook   ║
╚════════════════════════════════════════════════════════════════╝
"""
import os
import sys
import json
import time
from datetime import datetime
from typing import List, Dict

# Import modules
from config import ARTICLES_PER_RUN, POST_DELAY_SECONDS, LOG_DIR
from rss_fetcher import RSSFetcher, FALLBACK_ARTICLES
from translator import ArticleTranslator
from facebook_poster import FacebookPoster
from database import PostDatabase


class DailyHackerNewsAutomation:
    def __init__(self):
        self.rss_fetcher = RSSFetcher()
        self.translator = ArticleTranslator()
        self.facebook = FacebookPoster()
        self.database = PostDatabase()
        self.results = {
            "start_time": datetime.now().isoformat(),
            "success": 0,
            "failed": 0,
            "skipped": 0,
            "articles": []
        }
        
        # Đảm bảo log directory tồn tại
        os.makedirs(LOG_DIR, exist_ok=True)
    
    def fetch_articles(self) -> List[Dict]:
        """Lấy bài viết từ RSS hoặc fallback"""
        try:
            return self.rss_fetcher.get_latest_articles()
        except Exception as e:
            print(f"   ⚠️  RSS lỗi: {e}")
            print("   🔄 Dùng fallback articles")
            return FALLBACK_ARTICLES[:ARTICLES_PER_RUN]
    
    def filter_new_articles(self, articles: List[Dict]) -> List[Dict]:
        """Lọc bài chưa đăng"""
        new_articles = []
        for article in articles:
            if not self.database.is_posted(article['link']):
                new_articles.append(article)
            else:
                self.results["skipped"] += 1
                print(f"   ⏭️  Đã đăng trước đó: {article['title_en'][:40]}...")
        
        return new_articles
    
    def process_article(self, article: Dict) -> Dict:
        """Xử lý một bài viết: dịch và đăng"""
        # Dịch
        translated = self.translator.translate_article(article)
        
        # Đăng Facebook
        result = self.facebook.post_article(translated)
        
        # Lưu vào database
        self.database.mark_posted(
            link=article['link'],
            title_en=article['title_en'],
            title_vn=translated['title_vn'],
            post_id=result.get('post_id'),
            success=result['success']
        )
        
        return result
    
    def run(self):
        """Chạy automation"""
        print("═" * 62)
        print("  🎯 DAILY HACKER NEWS AUTOMATION")
        print(f"  📅 {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}")
        print("═" * 62)
        
        # Lấy bài viết
        articles = self.fetch_articles()
        
        # Lọc bài chưa đăng
        new_articles = self.filter_new_articles(articles)
        
        if not new_articles:
            print("\n✅ Không có bài mới nào cần đăng!")
            self.save_log()
            return
        
        print(f"\n📊 Sẽ đăng {len(new_articles)} bài mới\n")
        
        # Xử lý từng bài
        for i, article in enumerate(new_articles, 1):
            print(f"  [{i:02d}/{len(new_articles)}] {article['title_en'][:50]}...")
            
            result = self.process_article(article)
            result.update({
                "index": i,
                "title_en": article['title_en'],
                "link": article['link'],
                "processed_at": datetime.now().isoformat()
            })
            self.results["articles"].append(result)
            
            if result["success"]:
                self.results["success"] += 1
                print(f"      ✅ Thành công — ID: {result.get('post_id', 'N/A')}")
            else:
                self.results["failed"] += 1
                print(f"      ❌ Lỗi: {result['error'][:70]}")
            
            # Delay giữa các bài
            if i < len(new_articles):
                time.sleep(POST_DELAY_SECONDS)
        
        # Lưu log và báo cáo
        self.save_log()
        self.print_report()
    
    def save_log(self):
        """Lưu log kết quả"""
        self.results["end_time"] = datetime.now().isoformat()
        
        log_file = os.path.join(
            LOG_DIR,
            f"{datetime.now().strftime('%Y-%m-%d')}_hacker_news.json"
        )
        
        with open(log_file, "w", encoding="utf-8") as f:
            json.dump(self.results, f, ensure_ascii=False, indent=2)
        
        print(f"\n📋 Log: {log_file}")
    
    def print_report(self):
        """In báo cáo"""
        print("\n" + "═" * 62)
        print("  📊 KẾT QUẢ")
        print("═" * 62)
        print(f"  ✅ Thành công: {self.results['success']}")
        print(f"  ❌ Lỗi:       {self.results['failed']}")
        print(f"  ⏭️  Bỏ qua:    {self.results['skipped']}")
        print("═" * 62)
        
        # Stats từ database
        stats = self.database.get_stats()
        print(f"\n  📈 Tổng bài đã đăng: {stats['success']}/{stats['total']}")


def main():
    """Entry point"""
    try:
        automation = DailyHackerNewsAutomation()
        automation.run()
    except KeyboardInterrupt:
        print("\n\n⛔ Đã dừng bởi người dùng")
        sys.exit(0)
    except Exception as e:
        print(f"\n\n💥 Lỗi: {e}")
        sys.exit(1)


if __name__ == "__main__":
    main()