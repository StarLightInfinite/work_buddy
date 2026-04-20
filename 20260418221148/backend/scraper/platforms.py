"""
各平台抓取器实现
"""
import asyncio
from typing import Dict, Any, Optional
from bs4 import BeautifulSoup

from scraper.base_scraper import BaseScraper
from extractor.extractor import GenericExtractor


# ============== 华为应用市场 ==============
class HuaweiScraper(BaseScraper):
    """华为应用市场抓取器"""
    
    def __init__(self):
        super().__init__("华为应用市场")
    
    def get_wait_selector(self) -> Optional[str]:
        return ".app-detail"
    
    async def scrape(self, url: str, game_id: str) -> Dict[str, Any]:
        html_content = await self.fetch_page(url, self.get_wait_selector())
        filepath = self.save_raw_page(html_content, game_id)
        
        return {
            "platform": self.platform_name,
            "game_id": game_id,
            "url": url,
            "html_content": html_content,
            "filepath": str(filepath)
        }


class HuaweiExtractor(GenericExtractor):
    """华为应用市场数据提取器"""
    
    def __init__(self):
        selectors = {
            "game_name": ".app-detail .info-area h2, .app-detail h1",
            "reserve_count": ".app-detail .reserve-count, .app-detail .reserve-num",
            "download_count": ".app-detail .download-count, .app-detail .down-count",
            "rating": ".app-detail .score, .app-detail .star-score",
            "game_size": ".app-detail .size, .app-detail .app-size",
            "comment_count": ".app-detail .comment-count, .app-detail .comment-num",
            "update_time": ".app-detail .update-time, .app-detail .update-date",
        }
        super().__init__("华为应用市场", selectors)


# ============== 荣耀游戏中心 ==============
class HonorScraper(BaseScraper):
    """荣耀游戏中心抓取器"""
    
    def __init__(self):
        super().__init__("荣耀游戏中心")
    
    def get_wait_selector(self) -> Optional[str]:
        return ".game-detail"
    
    async def scrape(self, url: str, game_id: str) -> Dict[str, Any]:
        html_content = await self.fetch_page(url, self.get_wait_selector())
        filepath = self.save_raw_page(html_content, game_id)
        
        return {
            "platform": self.platform_name,
            "game_id": game_id,
            "url": url,
            "html_content": html_content,
            "filepath": str(filepath)
        }


class HonorExtractor(GenericExtractor):
    """荣耀游戏中心数据提取器"""
    
    def __init__(self):
        selectors = {
            "game_name": ".game-detail .game-name, .game-detail h1",
            "reserve_count": ".game-detail .reserve-num, .game-detail .reserve-count",
            "download_count": ".game-detail .download-num, .game-detail .down-count",
            "rating": ".game-detail .rating, .game-detail .score",
            "game_size": ".game-detail .size, .game-detail .game-size",
            "comment_count": ".game-detail .comment-num, .game-detail .comment-count",
            "update_time": ".game-detail .update-time",
        }
        super().__init__("荣耀游戏中心", selectors)


# ============== 4399游戏盒 ==============
class Game4399Scraper(BaseScraper):
    """4399游戏盒抓取器"""
    
    def __init__(self):
        super().__init__("4399游戏盒")
    
    def get_wait_selector(self) -> Optional[str]:
        return ".game-info"
    
    async def scrape(self, url: str, game_id: str) -> Dict[str, Any]:
        html_content = await self.fetch_page(url, self.get_wait_selector())
        filepath = self.save_raw_page(html_content, game_id)
        
        return {
            "platform": self.platform_name,
            "game_id": game_id,
            "url": url,
            "html_content": html_content,
            "filepath": str(filepath)
        }


class Game4399Extractor(GenericExtractor):
    """4399游戏盒数据提取器"""
    
    def __init__(self):
        selectors = {
            "game_name": ".game-info .game-title, .game-info h1",
            "download_count": ".game-info .down-count, .game-info .download-num",
            "rating": ".game-info .score, .game-info .rating",
            "game_size": ".game-info .size, .game-info .game-size",
            "comment_count": ".game-info .comment-count, .game-info .comment-num",
            "update_time": ".game-info .update-time",
        }
        super().__init__("4399游戏盒", selectors)


# ============== 九游 ==============
class JiuYouScraper(BaseScraper):
    """九游抓取器"""
    
    def __init__(self):
        super().__init__("九游")
    
    def get_wait_selector(self) -> Optional[str]:
        return ".game-detail"
    
    async def scrape(self, url: str, game_id: str) -> Dict[str, Any]:
        html_content = await self.fetch_page(url, self.get_wait_selector())
        filepath = self.save_raw_page(html_content, game_id)
        
        return {
            "platform": self.platform_name,
            "game_id": game_id,
            "url": url,
            "html_content": html_content,
            "filepath": str(filepath)
        }


class JiuYouExtractor(GenericExtractor):
    """九游数据提取器"""
    
    def __init__(self):
        selectors = {
            "game_name": ".game-detail .game-name, .game-detail h1",
            "reserve_count": ".game-detail .reserve-count, .game-detail .reserve-num",
            "download_count": ".game-detail .down-count, .game-detail .download-num",
            "rating": ".game-detail .score, .game-detail .rating",
            "game_size": ".game-detail .size",
            "comment_count": ".game-detail .comment-count",
            "follow_count": ".game-detail .follow-count, .game-detail .follow-num",
            "update_time": ".game-detail .update-time",
        }
        super().__init__("九游", selectors)


# ============== 小米游戏中心 ==============
class XiaomiScraper(BaseScraper):
    """小米游戏中心抓取器"""
    
    def __init__(self):
        super().__init__("小米游戏中心")
    
    def get_wait_selector(self) -> Optional[str]:
        return ".game-detail"
    
    async def scrape(self, url: str, game_id: str) -> Dict[str, Any]:
        html_content = await self.fetch_page(url, self.get_wait_selector())
        filepath = self.save_raw_page(html_content, game_id)
        
        return {
            "platform": self.platform_name,
            "game_id": game_id,
            "url": url,
            "html_content": html_content,
            "filepath": str(filepath)
        }


class XiaomiExtractor(GenericExtractor):
    """小米游戏中心数据提取器"""
    
    def __init__(self):
        selectors = {
            "game_name": ".game-detail .game-name, .game-detail h1",
            "download_count": ".game-detail .down-count, .game-detail .download-num",
            "rating": ".game-detail .score, .game-detail .rating",
            "game_size": ".game-detail .size",
            "comment_count": ".game-detail .comment-count",
            "update_time": ".game-detail .update-time",
        }
        super().__init__("小米游戏中心", selectors)


# ============== VIVO游戏中心 ==============
class VivoScraper(BaseScraper):
    """VIVO游戏中心抓取器"""
    
    def __init__(self):
        super().__init__("VIVO游戏中心")
    
    def get_wait_selector(self) -> Optional[str]:
        return ".game-detail"
    
    async def scrape(self, url: str, game_id: str) -> Dict[str, Any]:
        html_content = await self.fetch_page(url, self.get_wait_selector())
        filepath = self.save_raw_page(html_content, game_id)
        
        return {
            "platform": self.platform_name,
            "game_id": game_id,
            "url": url,
            "html_content": html_content,
            "filepath": str(filepath)
        }


class VivoExtractor(GenericExtractor):
    """VIVO游戏中心数据提取器"""
    
    def __init__(self):
        selectors = {
            "game_name": ".game-detail .game-name, .game-detail h1",
            "reserve_count": ".game-detail .reserve-count",
            "download_count": ".game-detail .down-count, .game-detail .download-num",
            "rating": ".game-detail .score, .game-detail .rating",
            "game_size": ".game-detail .size",
            "comment_count": ".game-detail .comment-count",
            "follow_count": ".game-detail .follow-count",
            "update_time": ".game-detail .update-time",
        }
        super().__init__("VIVO游戏中心", selectors)


# ============== 工厂函数 ==============
SCRAPER_MAP = {
    "huawei": (HuaweiScraper, HuaweiExtractor),
    "honor": (HonorScraper, HonorExtractor),
    "4399": (Game4399Scraper, Game4399Extractor),
    "jiuyou": (JiuYouScraper, JiuYouExtractor),
    "xiaomi": (XiaomiScraper, XiaomiExtractor),
    "vivo": (VivoScraper, VivoExtractor),
}

PLATFORM_URLS = {
    "huawei": "https://appgallery.cloud.huawei.com/gs/n/app/C114377067?locale=zh_CN&source=appshare&subsource=C114377067&shareTo=&shareFrom=gamebox",
    "honor": "https://gamecenter.cloud.honor.com/gamecenter/share-page/latest/index.html?shareId=dd0e25904bae4e52878b7d5d102f1267&shareTo=6&fromPageCode=08&assId=F196",
    "4399": "http://a.4399.cn/mobile/354667.html?from=yxh",
    "jiuyou": "http://a.9game.cn/wjtxd",
    "xiaomi": "https://game.xiaomi.com/game/62405294",
    "vivo": "https://game.vivo.com.cn/#/detail/219903/?source=2&share_channel=031%7C001%7C01%7C001",
}


def get_scraper_and_extractor(platform: str):
    """获取指定平台的抓取器和提取器类"""
    if platform not in SCRAPER_MAP:
        raise ValueError(f"Unknown platform: {platform}")
    return SCRAPER_MAP[platform]
