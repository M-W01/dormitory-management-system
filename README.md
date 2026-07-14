<div align="center">

# 🏢 Dormitory Management System

**一款基于 Flask + SQLAlchemy 的现代化宿舍管理系统**

<p>
  <img src="https://img.shields.io/badge/Python-3.10+-3776AB?logo=python&logoColor=white" alt="Python">
  <img src="https://img.shields.io/badge/Flask-2.3+-000000?logo=flask&logoColor=white" alt="Flask">
  <img src="https://img.shields.io/badge/SQLAlchemy-2.0+-D71F00?logo=sqlalchemy&logoColor=white" alt="SQLAlchemy">
  <img src="https://img.shields.io/badge/Bootstrap-5.3-7952B3?logo=bootstrap&logoColor=white" alt="Bootstrap">
  <img src="https://img.shields.io/badge/License-MIT-green.svg" alt="License">
</p>

<p>
  <a href="#-功能特性">功能特性</a> •
  <a href="#-界面预览">界面预览</a> •
  <a href="#-快速开始">快速开始</a> •
  <a href="#-项目结构">项目结构</a> •
  <a href="#-技术栈">技术栈</a>
</p>

</div>

---

## ✨ 功能特性

- 📊 **数据可视化仪表盘** — 实时展示学生、房间、入住率、维修等核心 KPI
- 👨‍🎓 **学生管理** — 完整的增删改查，支持按姓名/学号/学院搜索
- 🏠 **楼栋 & 房间管理** — 宿舍楼信息管理，房间容量与状态实时追踪
- 🛏️ **住宿管理** — 入住办理与退房登记，自动更新房间 occupancy
- 📝 **访客登记** — 访客信息记录与签离管理
- 🔧 **维修管理** — 报修提交、优先级设置、状态跟踪（待处理/处理中/已完成）
- 💰 **费用管理** — 住宿费、水电费等记录与缴费状态追踪
- 📢 **公告管理** — 系统公告发布，支持优先级与目标群体设置
- 🌙 **深色主题界面** — 现代化暗色 UI，沉浸式管理体验
- 📱 **响应式布局** — 适配桌面端与移动端浏览

---

## 🖼️ 界面预览

<table>
  <tr>
    <td width="50%">
      <img src="screenshots/login.png" alt="登录页">
      <p align="center"><b>🔐 沉浸式登录页</b></p>
    </td>
    <td width="50%">
      <img src="screenshots/dashboard.png" alt="仪表盘">
      <p align="center"><b>📊 数据仪表盘</b></p>
    </td>
  </tr>
  <tr>
    <td width="50%">
      <img src="screenshots/students.png" alt="学生管理">
      <p align="center"><b>👨‍🎓 学生管理</b></p>
    </td>
    <td width="50%">
      <img src="screenshots/buildings.png" alt="楼栋管理">
      <p align="center"><b>🏠 楼栋管理</b></p>
    </td>
  </tr>
</table>

---

## 🚀 快速开始

### 环境要求

- Python 3.10+
- SQLite（默认）或 MySQL 5.7+

### 安装步骤

```bash
# 1. 克隆仓库
git clone https://github.com/M-W01/dormitory-management-system.git
cd dormitory-management-system

# 2. 创建虚拟环境（推荐）
python -m venv venv

# Windows
venv\Scripts\activate
# macOS/Linux
source venv/bin/activate

# 3. 安装依赖
pip install -r requirements.txt

# 4. 配置环境变量（可选，默认使用 SQLite）
cp .env.example .env

# 5. 启动应用
python app.py
```

应用将在 `http://localhost:5000` 启动，默认管理员账户：

| 用户名 | 密码 |
|--------|------|
| `admin` | `admin123` |

---

## ⚙️ 配置说明

系统支持 **SQLite**（默认）和 **MySQL** 两种数据库，通过环境变量切换：

```env
# 数据库类型：sqlite / mysql
DB_TYPE=sqlite
DB_NAME=dormitory_management

# MySQL 配置（当 DB_TYPE=mysql 时生效）
DB_HOST=localhost
DB_PORT=3306
DB_USER=root
DB_PASSWORD=your_password
```

---

## 📁 项目结构

```
dormitory-management-system/
├── app.py                 # 应用入口
├── models.py              # SQLAlchemy 数据模型（9个核心实体）
├── routes.py              # RESTful API 路由
├── admin_routes.py        # 管理后台页面路由
├── requirements.txt       # Python 依赖
├── .env.example           # 环境变量模板
│
├── static/
│   ├── css/style.css      # 深色主题样式系统
│   └── js/                # 通用脚本 & 交互增强
│
├── templates/             # Jinja2 模板（11个管理页面）
│   ├── base.html          # 基础布局（侧边栏 + 顶部栏）
│   ├── login.html         # 登录页
│   ├── dashboard.html     # 仪表盘
│   ├── students.html      # 学生管理
│   ├── buildings.html     # 楼栋管理
│   ├── rooms.html         # 房间管理
│   ├── accommodation.html # 住宿管理
│   ├── visitors.html      # 访客登记
│   ├── maintenance.html   # 维修管理
│   ├── fees.html          # 费用管理
│   └── announcements.html # 公告管理
│
└── screenshots/           # 项目截图
```

---

## 🛠️ 技术栈

| 层级 | 技术 |
|------|------|
| **后端框架** | Flask + Flask-SQLAlchemy + Flask-CORS |
| **数据库** | SQLite（开发）/ MySQL（生产） |
| **前端样式** | Bootstrap 5 + 自定义深色主题 CSS |
| **前端交互** | Vanilla JS + jQuery + Font Awesome |
| **安全** | Werkzeug 密码哈希 + Session 认证 |

---

## 📡 API 概览

所有 API 均以 `/api` 为前缀，返回标准 JSON 格式：

| 模块 | 端点 | 说明 |
|------|------|------|
| 认证 | `POST /api/admin/login` | 管理员登录 |
| 学生 | `GET/POST/PUT/DELETE /api/students` | 学生 CRUD |
| 楼栋 | `GET/POST/PUT/DELETE /api/buildings` | 楼栋 CRUD |
| 房间 | `GET/POST/PUT/DELETE /api/rooms` | 房间 CRUD |
| 住宿 | `POST /api/accommodations/checkin` | 入住办理 |
| 访客 | `GET/POST /api/visitors` | 访客登记 |
| 维修 | `GET/POST/PUT /api/maintenance` | 维修管理 |
| 费用 | `GET/POST /api/fees` | 费用记录 |
| 公告 | `GET/POST/PUT/DELETE /api/announcements` | 公告管理 |
| 统计 | `GET /api/stats` | 系统统计数据 |

---

## 🤝 贡献指南

欢迎提交 Issue 和 Pull Request！

1. Fork 本仓库
2. 创建你的特性分支 (`git checkout -b feature/AmazingFeature`)
3. 提交更改 (`git commit -m 'Add some AmazingFeature'`)
4. 推送到分支 (`git push origin feature/AmazingFeature`)
5. 打开一个 Pull Request

---

## 📄 许可证

本项目基于 [MIT](LICENSE) 许可证开源。

---

<div align="center">

**Made with ❤️ by M-W01**

</div>
