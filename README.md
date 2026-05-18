## 1. 项目概述

### 1.1 目标与用途

本项目为**亚马逊手机产品评论的情感分析系统**（Sentiment Analysis of Mobile Phone Product Reviews on Amazon），实现英文电商评论的整体情感三分类与六维度细粒度分析。

**核心目标：**

- 支持用户输入单条英文手机评论，实时返回整体情感极性（positive/neutral/negative）、置信度及六维度细粒度分析结果。
- 支持按品牌或手机查看评论统计，展示总体情感分布与六维度统计。
- 针对亚马逊英文评论的口语化、俚语、噪声问题，提供专属文本预处理与标准化流程。
- 页面全部使用英文展示。

### 1.2 整体业务流程

1. **数据导入**：从本地 `Amazon_Unlocked_Mobile.xlsx` 导入手机与评论数据到 MySQL。
2. **模型训练**：离线训练整体情感三分类模型，保存到 `backend/artifacts/models/`。

### 1.3 数据集来源

本项目使用的数据集为 **Amazon Reviews: Unlocked Mobile Phones**（亚马逊解锁手机评论），来源如下：

| 项目 | 说明 |
|------|------|
| **数据集名称** | Amazon Reviews: Unlocked Mobile Phones |
| **发布平台** | Kaggle |
| **提供方** | PromptCloudHQ |
| **下载链接** | https://www.kaggle.com/datasets/PromptCloudHQ/amazon-reviews-unlocked-mobile-phones/data |
| **本地路径** | `backend/datasets/Amazon_Unlocked_Mobile.xlsx` |
| **主要字段** | Brand Name（品牌）、Rating（评分 1–5 星）、Reviews（评论文本） |

使用前需在 Kaggle 注册并下载，将 Excel 文件放入 `backend/datasets/` 目录。数据格式需包含 `Brand Name`、`Rating`、`Reviews` 三列。
3. **单条评论分析**：用户输入评论 → 预处理 → 整体情感预测 → 六维度分析 → 可选翻译 → 返回结果。
4. **品牌/手机统计**：选择品牌或手机 → 查询评论 → 逐条分析 → 聚合总体情感与六维度分布 → 展示图表与样本。

---

## 2. 技术栈详解

| 技术名称 | 解决问题 | 选型理由 | 落地文件/模块 |
|---------|----------|----------|----------------|
| **FastAPI** | Web API 框架 | 异步、类型安全、自动文档，适合前后端分离 | `backend/main.py`、`backend/app/api/` |
| **Vue 3 + Vite** | 前端 SPA | 轻量、响应式、易维护 | `frontend/src/` |
| **MySQL 8** | 持久化存储 | 存储手机、评论、用户数据 | `docker/docker-compose.yaml`、`backend/app/core/db.py` |
| **SQLAlchemy 2** | ORM | 类型安全、异步友好 | `backend/app/models/` |
| **scikit-learn** | 情感分类 | SGDClassifier + 混合特征，训练与推理统一 | `backend/app/services/sentiment_training_service.py`、`sentiment_inference_service.py` |
| **HybridTextVectorizer** | 文本特征 | 词 n-gram + 字符 n-gram + 统计特征，提升鲁棒性 | `backend/app/utils/hybrid_text_vectorizer.py` |
| **DeepSeek API**（可选） | 六维度分析增强 | 大模型理解上下文，提升维度分析准确率 | `backend/app/services/aspect_service.py` |
| **Docker Compose** | 数据库编排 | 统一启动 MySQL，避免本地环境差异 | `docker/docker-compose.yaml` |
| **Pinia** | 前端状态 | 轻量状态管理，用于认证状态 | `frontend/src/stores/auth.js` |
| **Axios** | HTTP 请求 | 调用后端 API | `frontend/src/api/` |

---

## 3. 项目结构

```text
ECom-Sentiment/
├── backend/
│   ├── app/
│   │   ├── api/
│   │   │   ├── routes/          # 路由：auth, phones, analytics, analyze, system
│   │   │   └── deps.py          # 依赖注入（认证等）
│   │   ├── core/
│   │   │   ├── config.py        # 配置（数据库、模型路径、DeepSeek 等）
│   │   │   ├── db.py            # 数据库连接
│   │   │   └── security.py      # 密码哈希、JWT
│   │   ├── models/              # 数据模型：PhoneDetail, PhoneComment, User
│   │   ├── schemas/             # Pydantic 请求/响应模型
│   │   ├── services/            # 业务服务
│   │   │   ├── aspect_service.py
│   │   │   ├── sentiment_inference_service.py
│   │   │   ├── sentiment_training_service.py
│   │   │   ├── text_preprocess_service.py
│   │   │   ├── analytics_service.py
│   │   │   ├── import_service.py
│   │   │   └── translation_service.py
│   │   └── utils/               # 工具：text_normalizer, slang_dict, aspect_keywords, text_scoring 等
│   ├── artifacts/
│   │   ├── models/              # 情感模型：sentiment_vectorizer.pkl, sentiment_classifier.pkl
│   │   ├── logs/                # 训练日志：train_metrics.json
│   │   └── figures/             # 训练图表：loss_curve.png, confusion_matrix.png
│   ├── datasets/                # 数据集：Amazon_Unlocked_Mobile.xlsx
│   ├── scripts/
│   │   ├── train_sentiment_model.py
│   │   ├── import_amazon_reviews.py
│   │   └── init_db.py
│   ├── main.py
│   ├── requirements.txt
│   └── .env.example
├── frontend/
│   ├── src/
│   │   ├── api/                 # 接口封装：auth, analyze, analytics, phones
│   │   ├── components/          # 组件：AppShell, AspectGrid, SentimentPill 等
│   │   ├── pages/               # 页面：AuthPage, AnalysisPage, PhonesPage, AnalyticsPage
│   │   ├── router/
│   │   ├── stores/
│   │   └── styles/
│   ├── package.json
│   └── vite.config.js
├── docker/
│   └── docker-compose.yaml      # MySQL 8 服务
└── docs/
    ├── 需求文档.txt
    └── 项目说明文档.md
```

---

## 4. 核心模块与算法实现

### 4.1 英文评论预处理

**模块**：`TextPreprocessService`、`text_normalizer`、`slang_dict`

**流程**：

1. 转小写、去 HTML、去 URL、去非文本符号。
2. 缩写展开（`CONTRACTION_MAP`：don't → do not 等）。
3. 重复字符归并（如 goooood → good）。
4. 俚语替换（`SLANG_MAP`：gr8 → great 等）。

**输入**：原始英文评论文本。  
**输出**：标准化英文文本。

### 4.2 整体情感三分类

**模块**：`SentimentTrainingService`、`SentimentInferenceService`、`HybridTextVectorizer`

**数据来源**：Kaggle 公开数据集 [Amazon Reviews: Unlocked Mobile Phones](https://www.kaggle.com/datasets/PromptCloudHQ/amazon-reviews-unlocked-mobile-phones/data)，本地路径 `backend/datasets/Amazon_Unlocked_Mobile.xlsx`，通过 `ImportService.build_training_dataframe()` 构建训练数据。评分映射规则：1–2 星 → negative，3 星 → neutral，4–5 星 → positive。

**特征**：

- 词 n-gram (1,2)、字符 n-gram (3,5)。
- 统计特征：log_token_count、unique_ratio、positive_count、negative_count、negation_count、contrast_count、aspect_hit_count、positive_ratio、negative_ratio、sentiment_balance。

**模型**：`SGDClassifier(loss="log_loss", class_weight="balanced")`，在线学习多轮。

**训练入口**：`python backend/scripts/train_sentiment_model.py --epochs 50`

**推理**：加载 `sentiment_vectorizer.pkl` 与 `sentiment_classifier.pkl`，对预处理后文本向量化并预测。若模型未加载，则回退到基于情感词典的规则预测。

**当前训练结果**（示例）：best_f1 ≈ 0.78，best_epoch=50，accuracy ≈ 0.90；negative/positive 表现较好，neutral 相对较弱。

### 4.3 六维度细粒度分析

**模块**：`AspectService`、`aspect_keywords`、`text_scoring`

**六维度**：performance、camera、battery、system、price、after-sales。

**实现方式**：

1. **模型**：调用模型 接口返回六维度 JSON，解析后填充结果。
2. **规则**：按维度关键词匹配句子，对命中句子用情感词典打分；未命中则 `not mentioned`。

**输入**：评论文本、整体情感标签。  
**输出**：六维度列表，每项含 aspect、sentiment（positive/negative/not mentioned）、confidence、evidence。

### 4.4 品牌/手机评论统计

**模块**：`AnalyticsService`

**流程**：按品牌或手机 ID 查询评论 → 对每条评论调用 `AspectService.analyze_text(prefer_llm=False)` → 聚合 overall 与六维度计数 → 返回分布与样本列表。

---

## 5. 关键接口与核心逻辑

### 5.1 单条评论分析

**接口**：`POST /api/analyze`

**请求体**：`{ "text": "评论内容", "include_translation": false }`

**逻辑**：

1. 若文本含中文，先调用 `TranslationService.translate_to_english` 转英文。
2. `SentimentInferenceService.predict` 得到 overall_sentiment、confidence、probabilities。
3. `AspectService.analyze_text` 得到六维度结果。
4. 若 `include_translation=true`，调用 `TranslationService.translate_to_chinese` 返回中文翻译。

**响应**：`original_text`、`cleaned_text`、`overall_sentiment`、`confidence`、`probabilities`、`aspects`、`translation`。

### 5.2 品牌/手机统计

**接口**：`GET /api/analytics/brand/{brand}`、`GET /api/analytics/phone/{phone_id}`

**逻辑**：`AnalyticsService.get_brand_summary` / `get_phone_summary` 查询评论，逐条分析并聚合。

**响应**：`target_type`、`target_value`、`total_comments`、`overall_distribution`、`aspect_distribution`、`samples`。

### 5.3 认证

**接口**：`POST /api/auth/login`、`POST /api/auth/register`

**逻辑**：`AuthService` 使用 `pbkdf2_sha256` 校验密码，签发 JWT。单条分析、统计等接口需 `Authorization: Bearer <token>`。

---

## 6. 主要交互链路

1. **登录**：`/auth` → 登录/注册 → 获取 token → 存入 Pinia → 跳转 `/analysis`。
2. **单条分析**：`/analysis` → 输入评论 → 点击分析 → `POST /api/analyze` → 展示 overall、confidence、六维度、可选翻译。
3. **品牌统计**：`/analytics` → 选择品牌 → `GET /api/analytics/brand/{brand}` → 展示总体情感图、六维度图、评论样本。
4. **手机列表**：`/phones` → 手机列表与筛选 → 点击手机进入详情 → 可查看该手机评论统计。

---

## 7. 需求实现对应关系

| 需求 | 实现位置 |
|------|----------|
| 输入单条评论，生成结果和细粒度维度分析 | `POST /api/analyze`、`AnalysisPage.vue` |
| 查看某品牌手机评论时增加细粒度维度分析 | `GET /api/analytics/brand/{brand}`、`AnalyticsPage.vue` |
| 保留总体积极、消极、中性统计 | `AnalyticsService._build_summary`、`overall_distribution` |
| 六维度：performance、camera、battery、system、price、after-sales | `AspectService`、`ASPECT_KEYWORDS` |
| 英文评论预处理（口语化、俚语、噪声） | `TextPreprocessService`、`text_normalizer`、`slang_dict` |
| 模型优化（俚语、中性识别） | `HybridTextVectorizer` 统计特征、`class_weight="balanced"` |
| 页面全部英文 | 前端文案、接口提示语均为英文 |

---

## 8. 运行与使用

### 8.1 环境要求

- Python 3.12
- Node.js 18+
- Docker（用于 MySQL）

### 8.2 安装与启动

**1. 启动 MySQL**

```bash
cd docker
docker-compose up -d
```

**2. 准备数据集**

从 [Kaggle - Amazon Reviews: Unlocked Mobile Phones](https://www.kaggle.com/datasets/PromptCloudHQ/amazon-reviews-unlocked-mobile-phones/data) 下载数据集，将 Excel 文件放入 `backend/datasets/` 并命名为 `Amazon_Unlocked_Mobile.xlsx`。

**3. 后端**

```bash
cd backend
cp .env.example .env
# 编辑 .env，配置 DEEPSEEK_API_KEY
pip install -r requirements.txt
python scripts/init_db.py
python scripts/import_amazon_reviews.py
# 模型已训练 不用再跑
python scripts/train_sentiment_model.py --epochs 50
uvicorn main:app --reload --host 0.0.0.0 --port 8000
```

**4. 前端**

```bash
cd frontend
pnpm install
pnpm dev
```

访问 `http://localhost:5173`，默认重定向到 `/auth`，登录后进入 `/analysis`。

### 8.3 基本使用

1. 注册/登录后进入分析页。
2. 在输入框粘贴英文手机评论，点击分析，查看整体情感与六维度结果。
3. 进入 Analytics 页选择品牌，查看该品牌评论的总体情感与六维度统计。
4. 进入 Phones 页浏览手机列表，点击手机可查看该手机评论统计。

- 

---

## 9. 训练产物说明

- **模型**：`backend/artifacts/models/sentiment_vectorizer.pkl`、`sentiment_classifier.pkl`
- **日志**：`backend/artifacts/logs/train_metrics.json`（含 epoch 明细、best_f1、best_epoch_report）
- **图表**：`backend/artifacts/figures/loss_curve.png`、`confusion_matrix.png`

训练时终端会输出每轮 epoch、train_loss、val_loss、accuracy、precision、recall、f1、耗时及 best_model_saved 提示。
