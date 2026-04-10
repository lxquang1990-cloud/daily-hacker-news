#!/usr/bin/env python3
"""
Facebook Poster module - Đăng bài lên Facebook
"""
import requests
import time
from typing import Dict, Optional
from config import (
    FACEBOOK_PAGE_ID, FACEBOOK_USER_TOKEN,
    POST_DELAY_SECONDS, MAX_RETRIES, RETRY_BACKOFF_SECONDS
)


class FacebookPoster:
    def __init__(self):
        self.page_id = FACEBOOK_PAGE_ID
        self.user_token = FACEBOOK_USER_TOKEN
        self.access_token = self._get_page_access_token()
        
    def _get_page_access_token(self) -> str:
        """Lấy Page Access Token từ User Token"""
        print("🔑 Đang lấy Page Access Token...")
        
        try:
            # Cách 1: /me/accounts
            resp = requests.get(
                "https://graph.facebook.com/v18.0/me/accounts",
                params={"access_token": self.user_token, "limit": 50},
                timeout=15
            )
            data = resp.json()
            pages = data.get("data", [])
            
            for page in pages:
                if page.get("id") == self.page_id:
                    token = page.get("access_token")
                    if token:
                        print(f"   ✅ Page Token OK: {page.get('name')}")
                        return token
            
            # Cách 2: /{page_id}?fields=access_token
            resp = requests.get(
                f"https://graph.facebook.com/v18.0/{self.page_id}",
                params={"fields": "access_token,name", "access_token": self.user_token},
                timeout=15
            )
            data = resp.json()
            if "access_token" in data:
                print(f"   ✅ Page Token OK: {data.get('name')}")
                return data["access_token"]
                
        except Exception as e:
            print(f"   ⚠️  Lỗi lấy Page Token: {e}")
        
        print("   ⚠️  Fallback: dùng User Token")
        return self.user_token
    
    def format_post(self, article: Dict) -> str:
        """Format nội dung bài đăng"""
        title = article.get('title_vn', article.get('title_en', ''))
        summary = article.get('summary_vn', '')
        link = article.get('link', '')
        
        # Giới hạn độ dài summary
        if len(summary) > 280:
            summary = summary[:280] + "..."
        
        return f"""📰 {title}

📌 {summary}

🔗 Đọc thêm: {link}
---
Nguồn: The Hacker News
Dịch tự động bởi AI
#HackerNews #BảoMật #CNTT #CyberSecurity"""
    
    def post_article(self, article: Dict) -> Dict:
        """Đăng bài với retry logic"""
        message = self.format_post(article)
        url = f"https://graph.facebook.com/v18.0/{self.page_id}/feed"
        
        headers = {
            "Authorization": f"Bearer {self.access_token}",
            "Content-Type": "application/json"
        }
        
        for attempt in range(1, MAX_RETRIES + 1):
            try:
                resp = requests.post(
                    url,
                    headers=headers,
                    json={"message": message},
                    timeout=30
                )
                data = resp.json()
                
                if resp.status_code == 200 and "id" in data:
                    return {"success": True, "post_id": data["id"]}
                else:
                    error = data.get("error", {})
                    err_msg = f"[{error.get('code', '?')}] {error.get('message', str(data))}"
                    
                    # Retry cho lỗi tạm thời
                    if error.get("code") in [1, 2, 17, 18, 80000]:
                        if attempt < MAX_RETRIES:
                            wait = RETRY_BACKOFF_SECONDS * attempt
                            print(f"     ⏳ Retry #{attempt}: chờ {wait}s...")
                            time.sleep(wait)
                            continue
                    
                    return {"success": False, "error": err_msg}
                    
            except requests.exceptions.Timeout:
                if attempt < MAX_RETRIES:
                    wait = RETRY_BACKOFF_SECONDS * attempt
                    print(f"     ⏳ Timeout, retry #{attempt}...")
                    time.sleep(wait)
                else:
                    return {"success": False, "error": "Timeout sau retries"}
                    
            except Exception as e:
                return {"success": False, "error": str(e)}
        
        return {"success": False, "error": "Max retries exceeded"}