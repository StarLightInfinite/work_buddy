"""
内容提取器 - 从HTML中提取游戏数据
"""
import re
import json
from abc import ABC, abstractmethod
from datetime import datetime
from typing import Dict, Any, Optional, Callable
from bs4 import BeautifulSoup


class BaseExtractor(ABC):
    """数据提取器基类"""
    
    def __init__(self, platform_name: str):
        self.platform_name = platform_name
    
    def extract(self, html_content: str, game_id: str) -> Dict[str, Any]:
        """
        执行数据提取
        
        Args:
            html_content: HTML内容
            game_id: 游戏标识
        
        Returns:
            提取的数据字典
        """
        soup = BeautifulSoup(html_content, 'lxml')
        
        data = {
            "platform": self.platform_name,
            "game_id": game_id,
            "collection_time": datetime.now(),
            "game_name": self._extract_game_name(soup),
            "reserve_count": self._extract_reserve_count(soup),
            "download_count": self._extract_download_count(soup),
            "rating": self._extract_rating(soup),
            "game_size": self._extract_game_size(soup),
            "rank": self._extract_rank(soup),
            "comment_count": self._extract_comment_count(soup),
            "follow_count": self._extract_follow_count(soup),
            "update_time": self._extract_update_time(soup),
            "raw_data": json.dumps(self._extract_raw_data(soup), ensure_ascii=False),
        }
        
        return data
    
    def _safe_extract(self, soup: BeautifulSoup, selector: str, 
                     extractor: Callable = lambda x: x.get_text(strip=True)) -> Optional[Any]:
        """安全提取元素"""
        try:
            element = soup.select_one(selector)
            if element:
                return extractor(element)
            return None
        except Exception:
            return None
    
    def _parse_number(self, text: str) -> Optional[int]:
        """解析数字（支持万、亿等单位）"""
        if not text:
            return None
        
        text = str(text).strip()
        
        # 移除非数字字符，保留小数点和单位
        match = re.search(r'([\d.]+)\s*([万亿wW])?', text)
        if not match:
            return None
        
        number = float(match.group(1))
        unit = match.group(2)
        
        if unit in ['万', 'w', 'W']:
            number *= 10000
        elif unit == '亿':
            number *= 100000000
        
        return int(number)
    
    def _parse_rating(self, text: str) -> Optional[float]:
        """解析评分"""
        if not text:
            return None
        
        match = re.search(r'([\d.]+)', str(text))
        if match:
            return float(match.group(1))
        return None
    
    @abstractmethod
    def _extract_game_name(self, soup: BeautifulSoup) -> Optional[str]:
        pass
    
    @abstractmethod
    def _extract_reserve_count(self, soup: BeautifulSoup) -> Optional[int]:
        pass
    
    @abstractmethod
    def _extract_download_count(self, soup: BeautifulSoup) -> Optional[int]:
        pass
    
    @abstractmethod
    def _extract_rating(self, soup: BeautifulSoup) -> Optional[float]:
        pass
    
    @abstractmethod
    def _extract_game_size(self, soup: BeautifulSoup) -> Optional[str]:
        pass
    
    @abstractmethod
    def _extract_rank(self, soup: BeautifulSoup) -> Optional[int]:
        pass
    
    @abstractmethod
    def _extract_comment_count(self, soup: BeautifulSoup) -> Optional[int]:
        pass
    
    @abstractmethod
    def _extract_follow_count(self, soup: BeautifulSoup) -> Optional[int]:
        pass
    
    @abstractmethod
    def _extract_update_time(self, soup: BeautifulSoup) -> Optional[str]:
        pass
    
    @abstractmethod
    def _extract_raw_data(self, soup: BeautifulSoup) -> Dict[str, Any]:
        """提取原始数据（用于调试和扩展）"""
        pass


class GenericExtractor(BaseExtractor):
    """通用提取器 - 基于CSS选择器配置"""
    
    def __init__(self, platform_name: str, selectors: Dict[str, str]):
        super().__init__(platform_name)
        self.selectors = selectors
    
    def _extract_by_selector(self, soup: BeautifulSoup, key: str) -> Optional[str]:
        """基于选择器提取文本"""
        selector = self.selectors.get(key)
        if not selector:
            return None
        return self._safe_extract(soup, selector)
    
    def _extract_game_name(self, soup: BeautifulSoup) -> Optional[str]:
        return self._extract_by_selector(soup, "game_name")
    
    def _extract_reserve_count(self, soup: BeautifulSoup) -> Optional[int]:
        text = self._extract_by_selector(soup, "reserve_count")
        return self._parse_number(text)
    
    def _extract_download_count(self, soup: BeautifulSoup) -> Optional[int]:
        text = self._extract_by_selector(soup, "download_count")
        return self._parse_number(text)
    
    def _extract_rating(self, soup: BeautifulSoup) -> Optional[float]:
        text = self._extract_by_selector(soup, "rating")
        return self._parse_rating(text)
    
    def _extract_game_size(self, soup: BeautifulSoup) -> Optional[str]:
        return self._extract_by_selector(soup, "game_size")
    
    def _extract_rank(self, soup: BeautifulSoup) -> Optional[int]:
        text = self._extract_by_selector(soup, "rank")
        return self._parse_number(text)
    
    def _extract_comment_count(self, soup: BeautifulSoup) -> Optional[int]:
        text = self._extract_by_selector(soup, "comment_count")
        return self._parse_number(text)
    
    def _extract_follow_count(self, soup: BeautifulSoup) -> Optional[int]:
        text = self._extract_by_selector(soup, "follow_count")
        return self._parse_number(text)
    
    def _extract_update_time(self, soup: BeautifulSoup) -> Optional[str]:
        return self._extract_by_selector(soup, "update_time")
    
    def _extract_raw_data(self, soup: BeautifulSoup) -> Dict[str, Any]:
        """提取所有可见文本作为原始数据"""
        raw_data = {}
        for key, selector in self.selectors.items():
            raw_data[key] = self._safe_extract(soup, selector)
        return raw_data
