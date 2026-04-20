"""
网页抓取基础类 - 使用 Playwright 处理动态渲染网页
"""
import asyncio
from abc import ABC, abstractmethod
from datetime import datetime
from pathlib import Path
from typing import Optional, Dict, Any
from playwright.async_api import async_playwright, Page, Browser


class BaseScraper(ABC):
    """游戏平台抓取器基类"""
    
    def __init__(self, platform_name: str, output_dir: str = "./raw_pages"):
        self.platform_name = platform_name
        self.output_dir = Path(output_dir)
        self.output_dir.mkdir(parents=True, exist_ok=True)
        self.browser: Optional[Browser] = None
        self.page: Optional[Page] = None
        
    async def __aenter__(self):
        """异步上下文管理器入口"""
        self.playwright = await async_playwright().start()
        self.browser = await self.playwright.chromium.launch(headless=True)
        self.page = await self.browser.new_page(
            viewport={"width": 1920, "height": 1080},
            user_agent="Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36"
        )
        return self
    
    async def __aexit__(self, exc_type, exc_val, exc_tb):
        """异步上下文管理器出口"""
        if self.page:
            await self.page.close()
        if self.browser:
            await self.browser.close()
        if self.playwright:
            await self.playwright.stop()
    
    async def fetch_page(self, url: str, wait_selector: Optional[str] = None, 
                        wait_time: int = 3) -> str:
        """
        抓取页面内容
        
        Args:
            url: 目标URL
            wait_selector: 等待加载的选择器
            wait_time: 额外等待时间（秒）
        
        Returns:
            HTML内容
        """
        if not self.page:
            raise RuntimeError("Scraper not initialized. Use async with context.")
        
        await self.page.goto(url, wait_until="networkidle")
        
        # 等待特定元素加载
        if wait_selector:
            try:
                await self.page.wait_for_selector(wait_selector, timeout=10000)
            except Exception as e:
                print(f"Warning: Wait selector timeout - {e}")
        
        # 额外等待，确保动态内容加载完成
        await asyncio.sleep(wait_time)
        
        # 获取页面HTML
        html_content = await self.page.content()
        return html_content
    
    def save_raw_page(self, html_content: str, game_id: str) -> Path:
        """
        保存原始页面内容
        
        Args:
            html_content: HTML内容
            game_id: 游戏标识
        
        Returns:
            保存的文件路径
        """
        timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")
        filename = f"{self.platform_name}_{game_id}_{timestamp}.html"
        filepath = self.output_dir / filename
        
        filepath.write_text(html_content, encoding="utf-8")
        return filepath
    
    @abstractmethod
    async def scrape(self, url: str, game_id: str) -> Dict[str, Any]:
        """
        执行抓取（子类必须实现）
        
        Args:
            url: 游戏详情页URL
            game_id: 游戏标识
        
        Returns:
            包含原始HTML和元数据的字典
        """
        pass
    
    @abstractmethod
    def get_wait_selector(self) -> Optional[str]:
        """返回页面加载等待选择器"""
        pass
