#!/usr/bin/env python3
"""
Translation module - Dịch bài viết sang tiếng Việt (MIỄN PHÍ)
Sử dụng Google Translate free hoặc LibreTranslate
"""
import re
import json
import html
from urllib.parse import quote
from typing import Optional
import requests
from config import TRANSLATION_SERVICE, LIBRETRANSLATE_URL, OPENAI_API_KEY


class ArticleTranslator:
    def __init__(self):
        self.service = TRANSLATION_SERVICE
        
    def _translate_google_free(self, text: str, target_lang: str = "vi") -> str:
        """Google Translate free (không cần API key)"""
        try:
            # Sử dụng Google Translate web endpoint
            url = "https://translate.googleapis.com/translate_a/single"
            params = {
                "client": "gtx",
                "sl": "auto",  # Auto detect
                "tl": target_lang,
                "dt": "t",
                "q": text
            }
            
            headers = {
                "User-Agent": "Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36"
            }
            
            response = requests.get(url, params=params, headers=headers, timeout=10)
            
            if response.status_code == 200:
                # Parse response: [[["translated", "original", ...], ...], ...]
                result = response.json()
                translated = ""
                for item in result[0]:
                    if item[0]:
                        translated += item[0]
                return translated
            else:
                raise Exception(f"HTTP {response.status_code}")
                
        except Exception as e:
            print(f"   ⚠️ Google Translate lỗi: {e}")
            return text
    
    def _translate_libretranslate(self, text: str, target_lang: str = "vi") -> str:
        """LibreTranslate (open source, có public instances miễn phí)"""
        try:
            url = f"{LIBRETRANSLATE_URL}/translate"
            payload = {
                "q": text,
                "source": "auto",
                "target": target_lang,
                "format": "text"
            }
            
            headers = {"Content-Type": "application/json"}
            response = requests.post(url, json=payload, headers=headers, timeout=10)
            
            if response.status_code == 200:
                result = response.json()
                return result.get("translatedText", text)
            else:
                raise Exception(f"HTTP {response.status_code}: {response.text}")
                
        except Exception as e:
            print(f"   ⚠️ LibreTranslate lỗi: {e}")
            return text
    
    def translate_text(self, text: str) -> str:
        """Dịch văn bản dùng service đã chọn"""
        if not text or len(text.strip()) == 0:
            return text
        
        # Thử service theo thứ tự ưu tiên
        if self.service == "google_free":
            result = self._translate_google_free(text)
            if result != text:
                return result
            # Fallback to libretranslate
            return self._translate_libretranslate(text)
        
        elif self.service == "libretranslate":
            return self._translate_libretranslate(text)
        
        else:
            return text
    
    def translate_title(self, title_en: str) -> str:
        """Dịch tiêu đề sang tiếng Việt"""
        print(f"   🔄 Dịch tiêu đề...")
        
        translated = self.translate_text(title_en)
        
        # Post-processing: viết hoa đầu câu
        if translated:
            translated = translated.strip()
            if translated:
                translated = translated[0].upper() + translated[1:]
        
        return translated if translated else title_en
    
    def translate_summary(self, summary_en: str) -> str:
        """Dịch tóm tắt sang tiếng Việt"""
        print(f"   🔄 Dịch tóm tắt...")
        
        # Giới hạn độ dài để dịch
        text_to_translate = summary_en[:800] if len(summary_en) > 800 else summary_en
        
        translated = self.translate_text(text_to_translate)
        
        # Post-processing
        if translated:
            translated = translated.strip()
            
            # Giới hạn độ dài output
            if len(translated) > 350:
                # Tìm dấu câu cuối cùng trong khoảng 280-350 ký tự
                cut = translated[:350]
                for punct in ['. ', '! ', '? ', '。', '！', '？']:
                    pos = cut.rfind(punct)
                    if pos > 150:
                        return cut[:pos+1]
                return cut[:300] + "..."
        
        return translated if translated else summary_en[:300]
    
    def translate_article(self, article: dict) -> dict:
        """Dịch toàn bộ bài viết"""
        print(f"   📄 Đang xử lý: {article['title_en'][:45]}...")
        
        translated = article.copy()
        translated['title_vn'] = self.translate_title(article['title_en'])
        translated['summary_vn'] = self.translate_summary(
            article.get('summary_en', article.get('description', ''))
        )
        
        return translated