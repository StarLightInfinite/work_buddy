"""
游戏平台数据采集系统 - 主入口
"""
import asyncio
import argparse
from datetime import datetime

from database.models import DatabaseManager, GameData
from scraper.platforms import get_scraper_and_extractor, PLATFORM_URLS


db_manager = DatabaseManager("./game_data.db")


async def scrape_single(platform: str, url: str, game_id: str):
    """采集单个平台"""
    print(f"[{datetime.now()}] 开始采集: {platform}")
    
    try:
        ScraperClass, ExtractorClass = get_scraper_and_extractor(platform)
        
        async with ScraperClass() as scraper:
            scrape_result = await scraper.scrape(url, game_id)
        
        extractor = ExtractorClass()
        extracted_data = extractor.extract(scrape_result["html_content"], game_id)
        extracted_data["raw_html_path"] = scrape_result["filepath"]
        
        session = db_manager.get_session()
        try:
            game_data = GameData(**extracted_data)
            db_manager.upsert_game_data(session, game_data)
            print(f"[{datetime.now()}] ✓ {platform} 采集成功")
        finally:
            session.close()
    
    except Exception as e:
        print(f"[{datetime.now()}] ✗ {platform} 采集失败: {e}")


async def scrape_all():
    """采集所有平台"""
    print(f"[{datetime.now()}] 开始全量采集...")
    
    tasks = []
    for platform, url in PLATFORM_URLS.items():
        game_id = url.split("/")[-1].split("?")[0] if "/" in url else platform
        tasks.append(scrape_single(platform, url, game_id))
    
    await asyncio.gather(*tasks, return_exceptions=True)
    print(f"[{datetime.now()}] 全量采集完成")


def init_db():
    """初始化数据库"""
    print("初始化数据库...")
    db_manager.create_tables()
    print("数据库初始化完成")


def run_api():
    """启动API服务"""
    import uvicorn
    from api.server import app
    
    print("启动API服务...")
    uvicorn.run(app, host="0.0.0.0", port=8000)


def main():
    parser = argparse.ArgumentParser(description="游戏平台数据采集系统")
    parser.add_argument("command", choices=["init", "scrape", "scrape-all", "api"],
                       help="执行命令: init(初始化), scrape(单平台采集), scrape-all(全量采集), api(启动API服务)")
    parser.add_argument("--platform", help="平台名称 (用于scrape命令)")
    parser.add_argument("--url", help="游戏详情页URL (用于scrape命令)")
    parser.add_argument("--game-id", help="游戏ID (用于scrape命令)")
    
    args = parser.parse_args()
    
    if args.command == "init":
        init_db()
    
    elif args.command == "scrape":
        if not args.platform:
            print("错误: scrape命令需要 --platform 参数")
            return
        
        platform = args.platform.lower()
        url = args.url or PLATFORM_URLS.get(platform)
        game_id = args.game_id or (url.split("/")[-1].split("?")[0] if url else platform)
        
        if not url:
            print(f"错误: 未知平台 {platform}")
            return
        
        asyncio.run(scrape_single(platform, url, game_id))
    
    elif args.command == "scrape-all":
        init_db()
        asyncio.run(scrape_all())
    
    elif args.command == "api":
        init_db()
        run_api()


if __name__ == "__main__":
    main()
