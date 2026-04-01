# 🌍 基于大数据技术的旅游个性化推荐系统

> **A Personalized Tourism Recommendation System Based on Big Data Technology**

![Python](https://img.shields.io/badge/Language-Python%203.9+-3776ab)
![Spark](https://img.shields.io/badge/BigData-PySpark%203.3-e25a1c)
![Hadoop](https://img.shields.io/badge/Storage-HDFS%203.3-ffcc00)
![Django](https://img.shields.io/badge/Backend-Django%204.2-092e20)
![Vue](https://img.shields.io/badge/Frontend-Vue%203-42b883)
![MySQL](https://img.shields.io/badge/Database-MySQL%208.0-4479a1)

## 📖 1. 项目简介 (Introduction)

### 1.1 背景与挑战
随着国民经济水平的提升，旅游已成为人们追求美好生活的重要方式。然而，面对互联网上浩如烟海的旅游信息（景点介绍、美食攻略、用户评价），游客往往陷入“选择困难症”。传统的旅游推荐平台大多存在以下痛点：
*   **信息割裂**: 景点推荐与美食推荐往往是分离的，游客在规划行程时，难以解决“玩完这个景点，附近有什么好吃的”这一高频刚需。
*   **推荐同质化**: 往往只推荐热门景点，忽视了长尾景点和用户的个性化偏好。
*   **数据时效性差**: 缺乏对海量用户实时评论数据的深度挖掘与分析。

### 1.2 项目目标
本项目致力于构建一个**全栈式、智能化、可视化的旅游大数据推荐平台**。系统以 Python 生态为核心，打通了从数据采集、分布式存储、离线计算到 Web 应用展示的完整数据链路。

通过引入 **LBS (Location Based Services)** 地理位置服务，系统创新性地实现了“景+食”的时空关联推荐；通过 **ALS (Alternating Least Squares)** 协同过滤算法，系统能够根据用户的历史评分数据，精准预测其可能感兴趣的景点和美食，实现“千人千面”的个性化服务。

### 1.3 覆盖范围 (Target Cities)
本项目的数据采集与服务覆盖全国主要热门旅游城市，包括但不限于：

*   **一线城市**: 北京, 上海, 广州, 深圳
*   **新一线/热门城市**: 成都, 杭州, 重庆, 西安, 武汉, 南京, 天津, 长沙, 苏州, 郑州, 青岛, 无锡, 宁波, 佛山, 沈阳, 大连, 厦门
*   **特色旅游城市**: 三亚, 昆明, 珠海, 海口, 哈尔滨, 丽江, 呼和浩特, 拉萨, 乌鲁木齐, 银川, 西宁, 兰州, 贵阳, 太原, 南宁, 石家庄, 长春, 济南, 合肥, 福州

---

## 🏗️ 2. 系统架构设计 (System Architecture)

本系统采用经典的 **B/S (Browser/Server)** 架构，底层依托于标准的大数据数仓分层体系。

### 2.1 数据仓库层 (Data Warehouse Layer)
系统遵循 **ODS -> DWD -> ADS** 的标准数仓分层架构：

*   **ODS (Operational Data Store, 原始数据层)**: 
    *   **存储介质**: **Hadoop HDFS** (Parquet/JSON 格式)。
    *   **来源**: Python Scrapy 爬虫抓取的原始景点、美食、评论数据。
    *   **作用**: 保持数据原貌，作为数仓的唯一输入源。
*   **DWD (Data Warehouse Detail, 明细数据层)**:
    *   **存储介质**: **Hadoop HDFS**。
    *   **处理**: 使用 Spark 进行数据清洗（去重、空值处理、格式转换）、维度关联。
    *   **作用**: 为上层计算提供干净、规范的明细数据。
*   **ADS (Application Data Store, 应用数据层)**:
    *   **存储介质**: **MySQL 8.0**。
    *   **处理**: 使用 Spark 进行核心算法计算 (LBS/ALS) 及指标聚合。
    *   **作用**: 存储最终的业务结果（如推荐列表、LBS 映射表、热门榜单），直接支撑 Web 端查询。

### 2.2 核心算法 (Core Algorithms)
*   **LBS 空间计算**: 基于 Haversine 公式计算景点与美食的地理距离 (阈值 3km)，生成 `ads_sight_food_mapping`。
*   **ALS 协同过滤**: 基于用户-物品评分矩阵训练隐语义模型，预测用户偏好，生成 `ads_user_recommendation`。

---

## 🛠️ 3. 详细环境与技术栈 (Environment & Stack)

### 3.1 操作系统
*   **开发环境**: Windows 10/11
*   **服务器环境**: Ubuntu 20.04 LTS

### 3.2 大数据技术栈
*   **分布式存储**: Hadoop 3.3.5 (HDFS)
*   **资源调度**: Hadoop YARN
*   **分布式计算**: Apache Spark 3.3.4 (Standalone Cluster)
*   **核心语言**: PySpark 3.5.0
*   **消息队列**: Apache Kafka 3.x (Confluent Platform)
*   **基础环境**: Java JDK 1.8

### 3.3 后端技术栈
*   **核心语言**: Python 3.9+
*   **Web 框架**: Django 4.2
*   **API 框架**: Django REST Framework (DRF)
*   **安全认证**: djangorestframework-simplejwt (JWT)
*   **后台 UI**: django-simpleui
*   **数据库驱动**: mysqlclient

### 3.4 前端技术栈
*   **运行环境**: Node.js 16+
*   **构建工具**: Vite 5.x
*   **核心框架**: Vue 3 (Composition API)
*   **路由管理**: Vue Router 4.x
*   **UI 组件库**: Element Plus
*   **HTTP 请求**: Axios
*   **数据可视化**: Apache ECharts 5.x, echarts-wordcloud

### 3.5 数据库与容器化
*   **应用数据库**: MySQL 8.0
*   **容器化技术**: Docker, Docker Compose

### 3.6 开发工具
*   **后端 IDE**: PyCharm Professional
*   **前端 IDE**: Visual Studio Code
*   **版本控制**: Git

---

## 🚀 4. 快速启动 (Quick Start)

### 4.1 基础设施启动
1.  启动 3 台 Ubuntu 虚拟机 (hadoop01, hadoop02, hadoop03)。
2.  在 `hadoop01` 节点启动 Docker 容器 (Kafka, MySQL)。
3.  在 `hadoop01` 节点启动 Hadoop HDFS 和 YARN。
4.  在 `hadoop01` 启动 Spark Master，并在所有节点启动 Spark Worker。

### 4.2 数据链路运行
1.  **数据采集 (Windows)**: 运行 Scrapy 爬虫，将数据存入本地 MySQL。
2.  **数据入仓 (Windows)**: 运行 Kafka Producer 脚本，将本地 MySQL 数据发送至 Kafka。
3.  **数据同步 (hadoop01)**: 运行 `kafka_to_hdfs.py`，将 Kafka 数据同步至 HDFS (ODS)。
4.  **离线计算 (hadoop01)**: 使用 `spark-submit` 提交 `spark_lbs.py`, `spark_als.py` 等脚本到 Spark 集群，计算结果并写入 MySQL (ADS)。

### 4.3 Web 应用启动
1.  **后端启动 (PyCharm)**:
    ```bash
    cd src/backend
    pip install -r requirements.txt
    python manage.py makemigrations
    python manage.py migrate
    python app.py
    ```
    *   **服务地址**: `http://127.0.0.1:8000`
    *   **后台管理**: `http://127.0.0.1:8000/admin/` (账号: admin / 密码: admin123)

2.  **前端启动 (VS Code)**:
    ```bash
    cd src/frontend
    npm install
    npm run dev
    ```
    *   **访问地址**: `http://localhost:5173/` (或终端显示的端口)

---

## ✨ 5. 核心功能与实现 (Features & Implementation)

### 🖥️ 5.1 C 端用户前台
1.  **用户认证**:
    *   支持账号密码注册/登录 (JWT 保护)。
    *   支持大数据测试账号免密登录。
2.  **首页 (数据大屏)**:
    *   全屏动态 Banner (Top 20 景点/美食轮播)。
    *   热门城市/评分趋势/标签词云图表。
    *   “猜你喜欢”个性化推荐流。
    *   热门景点/美食排行榜 (Top 20)。
3.  **详情页 (核心亮点)**:
    *   物品基础信息 (图片、评分、价格、简介)。
    *   **LBS 周边美食地图**: 自动居中，双色圆点标记，点击交互。
    *   **周边美食轮播**: 地图下方紧贴周边美食卡片，支持自动轮播与点击跳转。
    *   **收藏功能**: 真实入库，实时反馈。
4.  **独立功能页**:
    *   **词云分析**: 全屏展示热门标签。
    *   **游食联动**: 全屏展示全域景点美食分布。
    *   **我的收藏**: 查看与管理个人收藏列表。
    *   **全局搜索**: 支持搜索景点、美食、城市。

### 🛠️ 5.2 B 端管理后台
1.  **仪表盘**: 系统运行状态概览。
2.  **数据管理**:
    *   全量物品库 (只读)。
    *   LBS 映射关系 (只读)。
    *   ALS 推荐结果 (只读)。
3.  **业务管理**:
    *   用户管理 (User)。
    *   收藏管理 (Favorite)。
    *   评论管理 (Review)。

---

## 📂 6. 项目目录结构 (Structure)

```
PycharmProjects/
├── src/
│   ├── backend/              # Django 后端工程
│   │   ├── api/              # 核心 App
│   │   │   ├── models.py     # 数据库模型 (ORM)
│   │   │   ├── views.py      # 业务逻辑接口 (API)
│   │   │   ├── serializers.py# 数据序列化
│   │   │   └── urls.py       # 路由配置
│   │   ├── backend/          # 项目配置 (Settings)
│   │   ├── app.py            # 快速启动脚本
│   │   └── manage.py         # Django 管理脚本
│   └── frontend/             # Vue 前端工程
│       ├── src/
│       │   ├── views/        # 页面组件 (Home, Detail, Login...)
│       │   ├── layout/       # 布局组件 (Sidebar, Header)
│       │   ├── router/       # 路由配置
│       │   └── main.js       # 入口文件 (Axios 拦截器)
│       └── package.json      # 依赖配置
└── README.md                 # 项目说明文档
```

---

## 🎓 7. 致谢 (Acknowledgements)

感谢以下开源项目对本系统的支持：
*   [Apache Spark](https://spark.apache.org/)
*   [Django](https://www.djangoproject.com/)
*   [Vue.js](https://vuejs.org/)
*   [Element Plus](https://element-plus.org/)
*   [Apache ECharts](https://echarts.apache.org/)
*   [SimpleUI](https://simpleui.72wo.com/)
