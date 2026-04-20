# 游戏平台数据采集与可视化系统

渠道商务部游戏平台数据监控解决方案，支持从6大游戏平台自动采集数据并提供可视化分析。

## 功能特性

- **多平台数据采集**：支持华为、荣耀、4399、九游、小米、VIVO 6大平台
- **动态网页抓取**：使用 Playwright 处理 JavaScript 动态渲染页面
- **智能数据提取**：自动提取游戏名称、预约数、下载数、评分、评论数等关键指标
- **SQLite 数据存储**：轻量级本地数据库，支持数据更新和历史版本管理
- **可视化仪表板**：支持时间筛选、趋势分析、平台对比等多种图表展示
- **RESTful API**：FastAPI 后端提供完整的数据接口
- **定时任务支持**：支持外部定时工具调用重复执行

## 项目结构

```
.
├── backend/                 # Python 后端
│   ├── scraper/            # 网页抓取模块
│   │   ├── base_scraper.py # 基础抓取类
│   │   └── platforms.py    # 各平台抓取器实现
│   ├── extractor/          # 内容提取模块
│   │   └── extractor.py    # 数据提取器
│   ├── database/           # 数据存储模块
│   │   └── models.py       # 数据库模型
│   ├── api/                # API 服务
│   │   └── server.py       # FastAPI 服务
│   ├── main.py             # 主入口程序
│   └── requirements.txt    # Python 依赖
│
├── web/                     # React 前端
│   ├── src/
│   │   ├── components/     # 组件
│   │   │   ├── Dashboard.tsx   # 仪表板
│   │   │   ├── DataTable.tsx   # 数据表格
│   │   │   └── Charts.tsx      # 图表分析
│   │   ├── hooks/          # 自定义 Hooks
│   │   │   └── useApi.ts   # API 调用
│   │   ├── types/          # TypeScript 类型
│   │   ├── App.tsx         # 主应用
│   │   └── index.css       # 全局样式
│   ├── index.html
│   └── package.json
│
└── raw_pages/              # 原始网页保存目录
```

## 快速开始

### 1. 安装 Python 依赖

```bash
cd backend
pip install -r requirements.txt
playwright install chromium
```

### 2. 初始化数据库

```bash
python main.py init
```

### 3. 启动 API 服务

```bash
python main.py api
```

API 服务将在 http://localhost:8000 启动

### 4. 安装前端依赖并启动

```bash
cd web
npm install
npm run dev
```

前端将在 http://localhost:5173 启动

## 使用说明

### 命令行工具

```bash
# 初始化数据库
python main.py init

# 采集单个平台数据
python main.py scrape --platform huawei

# 采集所有平台数据
python main.py scrape-all

# 启动 API 服务
python main.py api
```

### API 接口

| 接口 | 方法 | 说明 |
|------|------|------|
| `/api/platforms` | GET | 获取平台列表 |
| `/api/data` | GET | 获取游戏数据（支持筛选） |
| `/api/stats/platforms` | GET | 获取平台统计 |
| `/api/scrape` | POST | 手动触发单平台采集 |
| `/api/scrape/all` | POST | 触发全平台采集 |

### 定时任务配置

使用外部定时工具（如 cron、Windows 任务计划程序）调用：

```bash
# 每小时采集一次
0 * * * * cd /path/to/project && python backend/main.py scrape-all
```

## 数据字段说明

| 字段 | 说明 |
|------|------|
| platform | 平台名称 |
| game_name | 游戏名称 |
| game_id | 平台游戏标识 |
| collection_time | 数据采集时间 |
| reserve_count | 预约数 |
| download_count | 下载数 |
| rating | 评分（1-5分） |
| game_size | 游戏大小 |
| rank | 排名 |
| comment_count | 评论数 |
| follow_count | 关注数 |
| update_time | 游戏更新时间 |

## 技术栈

- **后端**：Python 3.11+、FastAPI、Playwright、SQLAlchemy、BeautifulSoup4
- **前端**：React 18、TypeScript、Vite、Tailwind CSS、shadcn/ui、Recharts
- **数据库**：SQLite

## 注意事项

1. 首次运行需要安装 Playwright 浏览器：`playwright install chromium`
2. 部分平台可能有反爬机制，如遇问题可适当增加请求间隔
3. 原始网页保存在 `raw_pages/` 目录，可用于调试和审计
4. 数据更新基于 (平台, 游戏ID, 采集时间) 联合唯一键

## License

MIT
