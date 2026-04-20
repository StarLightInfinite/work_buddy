# MEMORY.md - 工作记忆

## 用户信息
- 用户使用中文，默认按中文习惯处理

## 工作任务记录

### 2026-04-18

#### 任务列表完成情况

| 序号 | 任务 | 状态 |
|------|------|------|
| 1 | 读取并解析PDF文档内容 | ✅ 已完成 |
| 2 | 分析文档结构，提取素材生成需求 | ✅ 已完成 |
| 3 | 基于需求生成AI绘画提示词 | ✅ 已完成 |
| 4 | 构建交互式网页，实现文档上传→提示词生成功能 | ✅ 已完成 |

#### 个性化详情页规范PDF分析任务
**任务来源**：任务列表

**完成工作**：
1. 使用EasyOCR对22页PNG图片进行OCR文字识别
2. 成功提取完整文档内容（pdf_ocr_content.txt）
3. 生成分析报告（个性化详情页规范_分析报告.md）

**文档摘要**：
- 名称：个性化详情页规范
- 日期：2024-01-02
- 内容：游戏详情页设计规范，包含头图、游戏信息、红包、九宫格抽奖、视频、图片、悬浮球等22种组件的尺寸和设计要求

#### 生成的交付物

| 文件 | 说明 |
|------|------|
| pdf_ocr_content.txt | OCR识别完整文本 |
| 个性化详情页规范_分析报告.md | 结构化分析报告 |
| ocr_extract.py | OCR脚本（可复用） |
| 素材生成需求清单.md | 任务2产物 - 所有素材生成需求 |
| AI绘画提示词库.md | 任务3产物 - 中英文AI绘画提示词 |
| index.html | 任务4产物 - 交互式网页 |

## 技术经验
- EasyOCR可以独立完成OCR识别，不需要Tesseract OCR引擎
- pytesseract需要系统安装Tesseract才能工作

### 2026-04-19

#### 游戏平台数据采集与可视化系统

**任务来源**：渠道商务部需求

**完成工作**：
1. 构建完整的游戏平台数据采集系统
2. 实现6个平台（华为、荣耀、4399、九游、小米、VIVO）的网页抓取
3. 开发内容提取器和SQLite数据存储
4. 构建FastAPI后端服务和React可视化前端

**项目结构**：
```
backend/          # Python后端
├── scraper/      # Playwright网页抓取
├── extractor/    # 数据提取器
├── database/     # SQLite数据库模型
├── api/          # FastAPI服务
└── main.py       # 主入口

web/              # React前端
├── src/components/  # Dashboard/Charts/DataTable
├── src/hooks/       # API调用hooks
└── src/types/       # TypeScript类型
```

**核心功能**：
- 动态网页抓取（Playwright）
- 智能数据提取（预约数、下载数、评分等）
- 数据更新机制（按采集时间upsert）
- 可视化仪表板（趋势图、对比图、数据表）
- 定时任务支持（命令行工具）

**启动方式**：
```bash
# 后端
pip install -r backend/requirements.txt
playwright install chromium
python backend/main.py api

# 前端
cd web && npm install && npm run dev
```

