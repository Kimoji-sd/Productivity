# Productivity OS

将 [productivity skill](../productivity-1.0.4) 改造为独立 Web App：AI 聊天面板 + 手动 CRUD 面板，数据存储在 SQLite。

## 技术栈

- **前端**: React 18 + TypeScript + Tailwind CSS + shadcn/ui 风格组件
- **后端**: FastAPI + SQLAlchemy + SQLite
- **AI**: OpenAI 兼容 API，system prompt 注入 SKILL.md / frameworks.md / traps.md 及场景文件

## UI 风格

飞书风格：左侧深蓝导航 (#1A1F36)、白底内容区 (#F5F6F8)、主色 #3B5DF6、零阴影卡片。

## 快速启动

### 1. 后端

```bash
cd backend
python -m venv .venv
.venv\Scripts\activate        # Windows
pip install -r requirements.txt
copy .env.example .env        # 配置 LLM_API_KEY
uvicorn app.main:app --reload
```

后端运行在 http://127.0.0.1:8000

### 2. 前端

```bash
cd frontend
npm install
npm run dev
```

前端运行在 http://localhost:5173（已配置 API 代理）

## 环境变量

| 变量 | 说明 |
|------|------|
| `LLM_API_KEY` | LLM API 密钥 |
| `LLM_BASE_URL` | API 地址，默认 OpenAI |
| `LLM_MODEL` | 模型名称 |
| `DATABASE_URL` | SQLite 路径 |

## 功能模块

- 仪表盘：焦点卡片、燃尽图、习惯热力图、项目进度、能量分布
- 目标 / 项目 / 任务（列表 + 看板）/ 习惯 / 规划 / 回顾
- 承诺 / 专注 / 日常程序 / 收件箱 / 暂存想法 / 个人设置
- AI 管家：右下角悬浮按钮，自然语言创建和更新数据

## 项目结构

```
productivity-os/
├── frontend/     # React Web App
├── backend/      # FastAPI + SQLite
└── README.md
```

Skill 知识库文件位于 `backend/app/prompts/`（从 productivity-1.0.4 复制）。
