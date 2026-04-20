"""
FastAPI 后端服务
"""
import asyncio
import os
from datetime import datetime, timedelta
from typing import List, Optional, Dict, Any
from contextlib import asynccontextmanager

from fastapi import FastAPI, HTTPException, Query
from fastapi.middleware.cors import CORSMiddleware
from fastapi.responses import StreamingResponse
from pydantic import BaseModel

import sys
sys.path.insert(0, "c:/Users/admin/WorkBuddy/20260418221148/backend")

from database.models import DatabaseManager, GameData
from scraper.platforms import get_scraper_and_extractor, PLATFORM_URLS


# 全局数据库管理器
db_manager = DatabaseManager("./game_data.db")


# ============== Pydantic 模型 ==============
class GameDataResponse(BaseModel):
    id: int
    platform: str
    game_name: Optional[str]
    game_id: str
    collection_time: str
    reserve_count: Optional[int]
    download_count: Optional[int]
    rating: Optional[float]
    game_size: Optional[str]
    rank: Optional[int]
    comment_count: Optional[int]
    follow_count: Optional[int]
    update_time: Optional[str]
    created_at: str


class PlatformStats(BaseModel):
    platform: str
    game_count: int
    latest_collection: Optional[str]


class ScrapeRequest(BaseModel):
    platform: str
    game_id: str
    url: Optional[str] = None


class ScrapeResponse(BaseModel):
    success: bool
    message: str
    data: Optional[GameDataResponse] = None


# ============== 生命周期管理 ==============
@asynccontextmanager
async def lifespan(app: FastAPI):
    """应用生命周期管理"""
    # 启动时创建表
    db_manager.create_tables()
    yield
    # 关闭时清理资源


# ============== FastAPI 应用 ==============
app = FastAPI(
    title="游戏平台数据采集API",
    description="游戏平台数据采集与可视化系统后端API",
    version="1.0.0",
    lifespan=lifespan
)

# CORS配置
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)


# ============== API 路由 ==============
@app.get("/")
async def root():
    """根路径"""
    return {"message": "游戏平台数据采集API", "version": "1.0.0"}


@app.get("/api/platforms", response_model=List[str])
async def get_platforms():
    """获取所有支持的平台列表"""
    return list(PLATFORM_URLS.keys())


@app.get("/api/data", response_model=List[GameDataResponse])
async def get_game_data(
    platform: Optional[str] = Query(None, description="平台名称"),
    game_id: Optional[str] = Query(None, description="游戏ID"),
    start_date: Optional[str] = Query(None, description="开始日期 (YYYY-MM-DD)"),
    end_date: Optional[str] = Query(None, description="结束日期 (YYYY-MM-DD)"),
    limit: int = Query(100, ge=1, le=1000, description="返回记录数限制")
):
    """
    获取游戏数据，支持筛选
    """
    session = db_manager.get_session()
    
    try:
        query = session.query(GameData)
        
        # 应用筛选条件
        if platform:
            query = query.filter(GameData.platform == platform)
        if game_id:
            query = query.filter(GameData.game_id == game_id)
        if start_date:
            start_dt = datetime.strptime(start_date, "%Y-%m-%d")
            query = query.filter(GameData.collection_time >= start_dt)
        if end_date:
            end_dt = datetime.strptime(end_date, "%Y-%m-%d") + timedelta(days=1)
            query = query.filter(GameData.collection_time < end_dt)
        
        # 按时间倒序排列
        query = query.order_by(GameData.collection_time.desc())
        query = query.limit(limit)
        
        results = query.all()
        return [GameDataResponse(**item.to_dict()) for item in results]
    
    finally:
        session.close()


@app.get("/api/stats/platforms", response_model=List[PlatformStats])
async def get_platform_stats():
    """获取各平台统计数据"""
    session = db_manager.get_session()
    
    try:
        from sqlalchemy import func
        
        stats = session.query(
            GameData.platform,
            func.count(GameData.id).label("game_count"),
            func.max(GameData.collection_time).label("latest_collection")
        ).group_by(GameData.platform).all()
        
        return [
            PlatformStats(
                platform=s.platform,
                game_count=s.game_count,
                latest_collection=s.latest_collection.isoformat() if s.latest_collection else None
            )
            for s in stats
        ]
    
    finally:
        session.close()


@app.post("/api/scrape", response_model=ScrapeResponse)
async def scrape_game(request: ScrapeRequest):
    """
    手动触发数据采集
    """
    platform = request.platform.lower()
    game_id = request.game_id
    
    # 获取URL
    url = request.url or PLATFORM_URLS.get(platform)
    if not url:
        raise HTTPException(status_code=400, detail=f"Unknown platform: {platform}")
    
    try:
        # 获取抓取器和提取器
        ScraperClass, ExtractorClass = get_scraper_and_extractor(platform)
        
        # 执行抓取
        async with ScraperClass() as scraper:
            scrape_result = await scraper.scrape(url, game_id)
        
        # 执行数据提取
        extractor = ExtractorClass()
        extracted_data = extractor.extract(scrape_result["html_content"], game_id)
        extracted_data["raw_html_path"] = scrape_result["filepath"]
        
        # 保存到数据库
        session = db_manager.get_session()
        try:
            game_data = GameData(**extracted_data)
            db_manager.upsert_game_data(session, game_data)
            
            # 重新查询获取完整数据
            result = session.query(GameData).filter_by(
                platform=extracted_data["platform"],
                game_id=game_id,
                collection_time=extracted_data["collection_time"]
            ).first()
            
            return ScrapeResponse(
                success=True,
                message="数据采集成功",
                data=GameDataResponse(**result.to_dict())
            )
        finally:
            session.close()
    
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"数据采集失败: {str(e)}")


@app.post("/api/scrape/all")
async def scrape_all_platforms():
    """
    采集所有平台的数据
    """
    results = []
    
    for platform, url in PLATFORM_URLS.items():
        try:
            # 从URL中提取游戏ID
            game_id = url.split("/")[-1].split("?")[0] if "/" in url else platform
            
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
                results.append({"platform": platform, "status": "success"})
            finally:
                session.close()
        
        except Exception as e:
            results.append({"platform": platform, "status": "error", "message": str(e)})
    
    return {"results": results}


# ============== 采集任务状态存储 ==============
# 全局任务日志（内存存储，最近 500 条）
_task_logs: List[Dict[str, Any]] = []
_task_status: Dict[str, Any] = {
    "is_running": False,
    "current_platform": None,
    "start_time": None,
    "results": [],
}

def _add_log(level: str, message: str, platform: str = None):
    """添加日志条目"""
    entry = {
        "time": datetime.now().strftime("%H:%M:%S"),
        "level": level,   # info / success / error / warn
        "message": message,
        "platform": platform,
    }
    _task_logs.append(entry)
    if len(_task_logs) > 500:
        _task_logs.pop(0)
    print(f"[{entry['time']}][{level.upper()}] {message}")


@app.get("/api/task/status")
async def get_task_status():
    """获取当前采集任务状态"""
    return {
        **_task_status,
        "recent_logs": _task_logs[-50:],   # 最近 50 条日志
    }


@app.get("/api/task/logs")
async def get_task_logs(offset: int = Query(0, ge=0)):
    """获取采集日志（支持分页）"""
    return {
        "total": len(_task_logs),
        "logs": _task_logs[offset:offset + 100],
    }


@app.post("/api/collect")
async def collect_all_platforms():
    """
    触发全平台采集（带详细日志）
    """
    global _task_status, _task_logs

    if _task_status["is_running"]:
        return {"success": False, "message": "已有采集任务在运行中，请等待完成"}

    # 重置状态
    _task_logs.clear()
    _task_status = {
        "is_running": True,
        "current_platform": None,
        "start_time": datetime.now().isoformat(),
        "results": [],
    }

    # 后台异步执行
    asyncio.create_task(_run_collect_all())
    return {"success": True, "message": "采集任务已启动，请查看采集状态面板"}


@app.post("/api/collect/{platform}")
async def collect_single_platform(platform: str):
    """触发单平台采集"""
    global _task_status

    if _task_status["is_running"]:
        return {"success": False, "message": "已有采集任务在运行中"}

    _task_logs.clear()
    _task_status = {
        "is_running": True,
        "current_platform": platform,
        "start_time": datetime.now().isoformat(),
        "results": [],
    }

    asyncio.create_task(_run_collect_single(platform))
    return {"success": True, "message": f"已启动 {platform} 平台采集"}


async def _run_collect_all():
    """后台执行全量采集"""
    global _task_status

    _add_log("info", f"开始全量采集，共 {len(PLATFORM_URLS)} 个平台")

    for platform, url in PLATFORM_URLS.items():
        _task_status["current_platform"] = platform
        await _collect_platform(platform, url)

    _task_status["is_running"] = False
    _task_status["current_platform"] = None
    success_count = sum(1 for r in _task_status["results"] if r["status"] == "success")
    fail_count = len(_task_status["results"]) - success_count
    _add_log("info", f"全量采集完成：成功 {success_count} 个，失败 {fail_count} 个")


async def _run_collect_single(platform: str):
    """后台执行单平台采集"""
    global _task_status

    url = PLATFORM_URLS.get(platform)
    if not url:
        _add_log("error", f"未知平台: {platform}")
        _task_status["is_running"] = False
        return

    await _collect_platform(platform, url)
    _task_status["is_running"] = False
    _task_status["current_platform"] = None
    _add_log("info", f"单平台采集完成: {platform}")


async def _collect_platform(platform: str, url: str):
    """执行单个平台采集，带详细日志"""
    _add_log("info", f"[{platform}] 开始采集，目标URL: {url}", platform)

    try:
        game_id = url.split("/")[-1].split("?")[0] if "/" in url else platform

        # 获取抓取器
        ScraperClass, ExtractorClass = get_scraper_and_extractor(platform)
        _add_log("info", f"[{platform}] 启动 Playwright 浏览器...", platform)

        async with ScraperClass() as scraper:
            _add_log("info", f"[{platform}] 正在访问页面，等待加载...", platform)
            scrape_result = await scraper.scrape(url, game_id)

        filepath = scrape_result.get("filepath", "")
        html_size = len(scrape_result.get("html_content", ""))
        _add_log("success", f"[{platform}] 页面抓取成功，HTML 大小: {html_size//1024}KB，已保存到: {os.path.basename(filepath)}", platform)

        # 数据提取
        _add_log("info", f"[{platform}] 开始解析数据...", platform)
        extractor = ExtractorClass()
        extracted_data = extractor.extract(scrape_result["html_content"], game_id)
        extracted_data["raw_html_path"] = filepath

        # 汇报提取字段
        non_null_fields = {k: v for k, v in extracted_data.items() if v is not None and k not in ("platform", "game_id", "collection_time", "raw_data", "raw_html_path")}
        if non_null_fields:
            fields_str = "，".join(f"{k}={v}" for k, v in non_null_fields.items())
            _add_log("success", f"[{platform}] 解析到数据：{fields_str}", platform)
        else:
            _add_log("warn", f"[{platform}] 未解析到有效字段，CSS 选择器可能需要更新", platform)

        # 保存数据库
        session = db_manager.get_session()
        try:
            game_data = GameData(**extracted_data)
            db_manager.upsert_game_data(session, game_data)
            _add_log("success", f"[{platform}] 数据已保存到数据库", platform)
        finally:
            session.close()

        _task_status["results"].append({
            "platform": platform,
            "status": "success",
            "game_id": game_id,
            "file": os.path.basename(filepath),
            "fields_found": len(non_null_fields),
            "extracted": non_null_fields,
        })

    except Exception as e:
        _add_log("error", f"[{platform}] 采集失败: {str(e)}", platform)
        _task_status["results"].append({
            "platform": platform,
            "status": "error",
            "message": str(e),
        })


# ============== 原始文件接口 ==============

@app.get("/api/files")
async def list_raw_files(platform: str = Query(None)):
    """列出所有已采集的原始 HTML 文件"""
    raw_dir = "c:/Users/admin/WorkBuddy/20260418221148/backend/raw_pages"
    if not os.path.exists(raw_dir):
        return {"files": []}

    files = []
    for fname in sorted(os.listdir(raw_dir), reverse=True):
        if not fname.endswith(".html"):
            continue
        if platform and not fname.lower().startswith(platform.lower()):
            continue
        fpath = os.path.join(raw_dir, fname)
        stat = os.stat(fpath)
        files.append({
            "name": fname,
            "size": stat.st_size,
            "size_kb": round(stat.st_size / 1024, 1),
            "modified": datetime.fromtimestamp(stat.st_mtime).strftime("%Y-%m-%d %H:%M:%S"),
        })

    return {"files": files[:100]}  # 最多返回 100 个


@app.get("/api/files/{filename}/preview")
async def preview_raw_file(filename: str, lines: int = Query(200, ge=10, le=2000)):
    """预览原始 HTML 文件前 N 行"""
    raw_dir = "c:/Users/admin/WorkBuddy/20260418221148/backend/raw_pages"
    # 安全检查：只允许 .html 后缀
    if not filename.endswith(".html") or "/" in filename or "\\" in filename:
        raise HTTPException(status_code=400, detail="Invalid filename")

    fpath = os.path.join(raw_dir, filename)
    if not os.path.exists(fpath):
        raise HTTPException(status_code=404, detail="File not found")

    try:
        with open(fpath, "r", encoding="utf-8", errors="replace") as f:
            all_lines = f.readlines()
        total_lines = len(all_lines)
        preview_lines = all_lines[:lines]
        return {
            "filename": filename,
            "total_lines": total_lines,
            "preview_lines": lines,
            "content": "".join(preview_lines),
        }
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))


# ============== 启动入口 ==============
if __name__ == "__main__":
    import uvicorn
    uvicorn.run(app, host="0.0.0.0", port=8000)
