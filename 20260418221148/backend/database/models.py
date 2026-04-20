"""
数据库模型定义
"""
from datetime import datetime
from typing import Optional
from sqlalchemy import create_engine, Column, Integer, String, Float, DateTime, Text, UniqueConstraint
from sqlalchemy.ext.declarative import declarative_base
from sqlalchemy.orm import sessionmaker

Base = declarative_base()


class GameData(Base):
    """游戏数据表 - 存储各平台采集的游戏数据"""
    __tablename__ = "game_data"
    
    id = Column(Integer, primary_key=True, autoincrement=True)
    platform = Column(String(50), nullable=False, index=True, comment="平台名称")
    game_name = Column(String(200), nullable=False, comment="游戏名称")
    game_id = Column(String(100), nullable=False, comment="平台游戏标识")
    collection_time = Column(DateTime, nullable=False, index=True, comment="数据采集时间")
    
    # 核心指标
    reserve_count = Column(Integer, nullable=True, comment="预约数")
    download_count = Column(Integer, nullable=True, comment="下载数")
    rating = Column(Float, nullable=True, comment="评分")
    game_size = Column(String(50), nullable=True, comment="游戏大小")
    rank = Column(Integer, nullable=True, comment="排名")
    comment_count = Column(Integer, nullable=True, comment="评论数")
    follow_count = Column(Integer, nullable=True, comment="关注数")
    update_time = Column(String(100), nullable=True, comment="更新时间")
    
    # 原始数据
    raw_data = Column(Text, nullable=True, comment="原始JSON数据")
    raw_html_path = Column(String(500), nullable=True, comment="原始HTML文件路径")
    
    # 元数据
    created_at = Column(DateTime, default=datetime.now, comment="记录创建时间")
    updated_at = Column(DateTime, default=datetime.now, onupdate=datetime.now, comment="记录更新时间")
    
    # 联合唯一约束：同一平台同一游戏在同一采集时间只有一条记录
    __table_args__ = (
        UniqueConstraint('platform', 'game_id', 'collection_time', name='uix_platform_game_time'),
    )
    
    def to_dict(self) -> dict:
        """转换为字典"""
        return {
            "id": self.id,
            "platform": self.platform,
            "game_name": self.game_name,
            "game_id": self.game_id,
            "collection_time": self.collection_time.isoformat() if self.collection_time else None,
            "reserve_count": self.reserve_count,
            "download_count": self.download_count,
            "rating": self.rating,
            "game_size": self.game_size,
            "rank": self.rank,
            "comment_count": self.comment_count,
            "follow_count": self.follow_count,
            "update_time": self.update_time,
            "created_at": self.created_at.isoformat() if self.created_at else None,
        }


class PlatformConfig(Base):
    """平台配置表 - 存储各平台的抓取配置"""
    __tablename__ = "platform_configs"
    
    id = Column(Integer, primary_key=True, autoincrement=True)
    name = Column(String(50), nullable=False, unique=True, comment="平台名称")
    base_url = Column(String(500), nullable=False, comment="平台基础URL")
    selector_config = Column(Text, nullable=True, comment="选择器配置JSON")
    is_active = Column(Integer, default=1, comment="是否启用")
    created_at = Column(DateTime, default=datetime.now)
    updated_at = Column(DateTime, default=datetime.now, onupdate=datetime.now)


# 数据库连接管理
class DatabaseManager:
    """数据库管理器"""
    
    def __init__(self, db_path: str = "./game_data.db"):
        self.db_path = db_path
        self.engine = create_engine(f"sqlite:///{db_path}", echo=False)
        self.SessionLocal = sessionmaker(bind=self.engine)
    
    def create_tables(self):
        """创建所有表"""
        Base.metadata.create_all(self.engine)
    
    def get_session(self):
        """获取数据库会话"""
        return self.SessionLocal()
    
    def upsert_game_data(self, session, game_data: GameData):
        """
        插入或更新游戏数据
        基于 (platform, game_id, collection_time) 联合唯一键
        """
        existing = session.query(GameData).filter_by(
            platform=game_data.platform,
            game_id=game_data.game_id,
            collection_time=game_data.collection_time
        ).first()
        
        if existing:
            # 更新现有记录
            existing.game_name = game_data.game_name
            existing.reserve_count = game_data.reserve_count
            existing.download_count = game_data.download_count
            existing.rating = game_data.rating
            existing.game_size = game_data.game_size
            existing.rank = game_data.rank
            existing.comment_count = game_data.comment_count
            existing.follow_count = game_data.follow_count
            existing.update_time = game_data.update_time
            existing.raw_data = game_data.raw_data
            existing.raw_html_path = game_data.raw_html_path
            existing.updated_at = datetime.now()
        else:
            # 插入新记录
            session.add(game_data)
        
        session.commit()
