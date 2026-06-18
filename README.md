# 宿舍管理系统

一个基于Python Flask和MySQL的宿舍管理系统，支持学生管理、宿舍楼管理、房间管理、住宿管理、访客登记等功能。

## 项目特色

- 🏠 **完整的宿舍管理功能**: 学生管理、宿舍楼管理、房间管理、住宿管理、访客登记
- 💻 **现代化Web界面**: 使用Bootstrap 5构建的响应式界面
- 📊 **数据可视化**: 统计图表和实时数据展示
- 🔐 **安全的管理员认证**: 完整的登录/登出功能
- 🗄️ **可靠的数据存储**: MySQL数据库存储
- 📱 **移动端友好**: 响应式设计，支持各种设备

## 技术栈

- **后端**: Python 3.x, Flask
- **数据库**: MySQL 8.0+
- **前端**: HTML5, CSS3, Bootstrap 5, JavaScript
- **图标**: Font Awesome 6
- **ORM**: SQLAlchemy

## 功能模块

### 1. 用户认证
- 管理员登录/登出
- 会话管理
- 权限控制

### 2. 学生管理
- 添加/编辑/删除学生信息
- 学生信息查询和筛选
- 批量导入/导出功能

### 3. 宿舍楼管理
- 宿舍楼信息维护
- 楼层和房间统计
- 入住率统计

### 4. 房间管理
- 房间信息管理
- 房间类型设置
- 房间容量和费用管理

### 5. 住宿管理
- 学生入住登记
- 办理退房手续
- 住宿历史记录

### 6. 访客登记
- 访客信息登记
- 访客签到/签离
- 访问记录查询

### 7. 统计报表
- 学生总数统计
- 入住率分析
- 访客流量统计

## 安装和运行

### 环境要求

- Python 3.8+
- MySQL 8.0+
- 现代浏览器

### 1. 克隆项目

```bash
git clone <repository-url>
cd 宿舍管理系统
```

### 2. 安装依赖

```bash
pip install -r requirements.txt
```

### 3. 配置数据库

编辑 `.env` 文件，配置数据库连接信息：

```env
# 数据库配置
DB_HOST=localhost
DB_PORT=3306
DB_USER=your_username
DB_PASSWORD=your_password
DB_NAME=dormitory_management

# Flask配置
SECRET_KEY=your_secret_key
DEBUG=True

# 应用配置
HOST=0.0.0.0
PORT=5000
```

### 4. 初始化数据库

```bash
python init_db.py
```

这个脚本会：
- 创建数据库
- 创建所有数据表
- 插入默认管理员账户

### 5. 启动应用

```bash
python app.py
```

### 6. 访问系统

打开浏览器访问: http://localhost:5000

默认管理员账户：
- 用户名: `admin`
- 密码: `admin123`

## 项目结构

```
宿舍管理系统/
├── app.py                 # Flask应用主文件
├── models.py              # 数据模型定义
├── routes.py              # API路由
├── admin_routes.py        # 管理员界面路由
├── init_db.py             # 数据库初始化脚本
├── requirements.txt       # Python依赖
├── .env                   # 环境变量配置
├── database.sql           # 数据库结构SQL
├── static/                # 静态文件目录
│   └── css/              # CSS样式文件
├── templates/             # 模板文件目录
│   ├── base.html         # 基础模板
│   ├── login.html        # 登录页面
│   ├── dashboard.html    # 仪表盘
│   ├── students.html     # 学生管理
│   ├── buildings.html    # 宿舍楼管理
│   ├── rooms.html        # 房间管理
│   ├── accommodation.html # 住宿管理
│   └── visitors.html     # 访客登记
└── README.md             # 项目说明
```

## 数据库设计

系统包含以下主要数据表：

- **admins**: 管理员账户
- **buildings**: 宿舍楼信息
- **rooms**: 房间信息
- **students**: 学生信息
- **accommodations**: 住宿记录
- **visitors**: 访客记录
- **repair_reports**: 维修报告
- **fees**: 费用记录
- **notices**: 通知公告

## 使用说明

### 管理员操作流程

1. **登录系统**
   - 访问登录页面
   - 输入管理员账户和密码

2. **查看仪表盘**
   - 系统概览
   - 统计数据
   - 快速操作

3. **学生管理**
   - 添加学生信息
   - 编辑/删除学生记录
   - 查询和筛选学生

4. **宿舍楼管理**
   - 添加宿舍楼
   - 编辑宿舍楼信息
   - 查看宿舍楼统计

5. **房间管理**
   - 创建房间
   - 设置房间类型和容量
   - 查看房间状态

6. **住宿管理**
   - 办理学生入住
   - 办理学生退房
   - 查看住宿记录

7. **访客登记**
   - 访客登记
   - 访客签离
   - 访客记录查询

## API文档

系统提供RESTful API，主要端点包括：

### 学生管理
- `GET /api/students` - 获取学生列表
- `POST /api/students` - 添加学生
- `PUT /api/students/{id}` - 更新学生信息
- `DELETE /api/students/{id}` - 删除学生

### 宿舍楼管理
- `GET /api/buildings` - 获取宿舍楼列表
- `POST /api/buildings` - 添加宿舍楼
- `PUT /api/buildings/{id}` - 更新宿舍楼信息
- `DELETE /api/buildings/{id}` - 删除宿舍楼

### 房间管理
- `GET /api/rooms` - 获取房间列表
- `POST /api/rooms` - 添加房间
- `PUT /api/rooms/{id}` - 更新房间信息
- `DELETE /api/rooms/{id}` - 删除房间

### 住宿管理
- `GET /api/accommodations` - 获取住宿记录
- `POST /api/accommodations/checkin` - 办理入住
- `POST /api/accommodations/{id}/checkout` - 办理退房

### 访客登记
- `GET /api/visitors` - 获取访客记录
- `POST /api/visitors/register` - 访客登记
- `POST /api/visitors/{id}/checkout` - 访客签离

## 开发计划

- [x] 基础架构搭建
- [x] 数据库设计
- [x] 后端API开发
- [x] 前端界面开发
- [x] 系统集成测试
- [ ] 移动端应用
- [ ] 报表导出功能
- [ ] 消息推送功能
- [ ] 数据备份功能

## 贡献指南

1. Fork 项目
2. 创建特性分支 (`git checkout -b feature/AmazingFeature`)
3. 提交更改 (`git commit -m 'Add some AmazingFeature'`)
4. 推送到分支 (`git push origin feature/AmazingFeature`)
5. 创建 Pull Request

## 许可证

本项目采用 MIT 许可证 - 查看 [LICENSE](LICENSE) 文件了解详情。

## 联系方式

如有问题或建议，请联系：
- 项目地址: [GitHub Repository]
- 邮箱: your.email@example.com

## 致谢

感谢以下开源项目的支持：
- Flask
- SQLAlchemy
- Bootstrap
- Font Awesome

---

**注意**: 请在生产环境中修改默认密码，并定期备份数据库。