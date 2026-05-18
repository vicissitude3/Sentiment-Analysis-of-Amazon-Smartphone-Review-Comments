# Project Documentation

## 1. Project Overview

### 1.1 Objectives and Purpose

This project is a system called "Sentiment Analysis System for Amazon Mobile Phone Product Reviews". It supports sentiment analysis and six-dimensional fine-grained analysis for both English and Chinese e-commerce reviews.

**Core Objectives:**

- Support users to input single English or Chinese mobile phone reviews, returning real-time overall sentiment polarity (positive/neutral/negative), confidence, and six-dimensional fine-grained analysis results.
- Support viewing review statistics by brand or phone model, displaying overall sentiment distribution and six-dimensional statistics.
- Provide specialized text preprocessing and normalization processes for colloquial English reviews, slang, and noise issues on Amazon.
- Support Chinese review sentiment analysis using a Chinese dataset to train an independent model.

### 1.2 Overall Business Process

1. **Data Import**: Import phone and review data from local `Amazon_Unlocked_Mobile.xlsx` into MySQL.
2. **Model Training**: Train offline overall sentiment classification models and save to `backend/artifacts/models/`.
3. **Single Review Analysis**: User inputs review → Preprocessing → Overall sentiment prediction → Six-dimensional analysis → Optional translation → Return results.
4. **Brand/Phone Statistics**: Select brand or phone → Query reviews → Analyze one by one → Aggregate overall sentiment and six-dimensional distribution → Display charts and samples.

### 1.3 Dataset Sources and Sizes

This project supports bilingual sentiment analysis (English and Chinese) using two datasets:

#### 1.3.1 English Dataset

**Amazon Reviews: Unlocked Mobile Phones**:

| Item | Description |
|------|-------------|
| **Dataset Name** | Amazon Reviews: Unlocked Mobile Phones |
| **Platform** | Kaggle |
| **Provider** | PromptCloudHQ |
| **Download Link** | https://www.kaggle.com/datasets/PromptCloudHQ/amazon-reviews-unlocked-mobile-phones/data |
| **Local Path** | `backend/datasets/Amazon_Unlocked_Mobile.xlsx` |
| **File Size** | ~24.45 MB |
| **Main Fields** | Brand Name, Rating (1-5 stars), Reviews |

**Dataset Size and Split**:

| Split | Number of Records | Percentage |
|-------|-------------------|------------|
| Training Set | 278,562 records | 80% |
| Validation Set | 69,641 records | 20% |
| **Total** | **348,203 records** | **100%** |

**Label Distribution**:

| Sentiment Label | Number of Records | Percentage |
|-----------------|-------------------|------------|
| negative | 81,751 records | ~23.5% |
| neutral | 27,295 records | ~7.8% |
| positive | 239,157 records | ~68.7% |

**Dataset Split Method**: During training, data is randomly split into training and validation sets at 80/20 ratio using `train_test_split` with stratification to maintain class distribution.

**Label Mapping**:

| Rating | Sentiment Label |
|--------|-----------------|
| 1-2 stars | negative |
| 3 stars | neutral |
| 4-5 stars | positive |

#### 1.3.2 Chinese Dataset

**Chinese-text-sentiment-classification-dataset**:

| Item | Description |
|------|-------------|
| **Dataset Name** | Chinese-text-sentiment-classification-dataset |
| **Content** | JD.com Product Reviews |
| **Local Path** | `backend/datasets/Chinese-text-sentiment-classification-dataset-master/` |
| **Data Format** | CSV with labels (-1/1) and review text |
| **Label Mapping** | `-1` → negative, `1` → positive |

**Chinese Dataset Structure:**
```
Chinese-text-sentiment-classification-dataset-master/
└── JD.com/           # JD.com product reviews
    ├── train.csv
    └── test.csv
```

**Dataset Size and Split:**

| File | Rows | Size | Percentage |
|------|------|------|------------|
| train.csv | 4,800 rows | ~4.5 MB | ~61.5% |
| test.csv | 3,000 rows | ~2.8 MB | ~38.5% |
| **Total** | **7,800 records** | **~7.3 MB** | **100%** |

**Usage**: During training, train.csv and test.csv are merged, resulting in approximately 7,800 records (slightly reduced after cleaning).

**Usage Instructions:**
- English dataset needs to be downloaded from Kaggle and placed in `backend/datasets/` directory as `Amazon_Unlocked_Mobile.xlsx`.
- Chinese dataset is already included in the project, no additional download required.

---

## 2. Technology Stack

| Technology | Problem Solved | Selection Reason | Implementation Files/Modules |
|------------|---------------|------------------|-------------------------------|
| **FastAPI** | Web API Framework | Async, type-safe, automatic documentation, suitable for frontend-backend separation | `backend/main.py`, `backend/app/api/` |
| **Vue 3 + Vite** | Frontend SPA | Lightweight, reactive, easy to maintain | `frontend/src/` |
| **MySQL 8** | Persistent Storage | Store phone, review, and user data | `docker/docker-compose.yaml`, `backend/app/core/db.py` |
| **SQLAlchemy 2** | ORM | Type-safe, async-friendly | `backend/app/models/` |
| **scikit-learn** | Sentiment Classification | SGDClassifier + hybrid features, supports both English and Chinese model training and inference | `backend/app/services/sentiment_training_service.py`, `sentiment_inference_service.py` |
| **HybridTextVectorizer** | Text Features | Word n-gram + character n-gram + statistical features, improves robustness | `backend/app/utils/hybrid_text_vectorizer.py` |
| **DeepSeek API** (Optional) | Enhanced Six-Dimensional Analysis | Large model understands context, improves dimension analysis accuracy | `backend/app/services/aspect_service.py` |
| **Docker Compose** | Database Orchestration | Unified MySQL startup, avoids local environment differences | `docker/docker-compose.yaml` |
| **Pinia** | Frontend State | Lightweight state management for authentication | `frontend/src/stores/auth.js` |
| **Axios** | HTTP Requests | Call backend APIs | `frontend/src/api/` |

---

## 3. Project Structure

```text
ECom-Sentiment/
├── backend/
│   ├── app/
│   │   ├── api/
│   │   │   ├── routes/          # Routes: auth, phones, analytics, analyze, system
│   │   │   └── deps.py          # Dependency injection (auth, etc.)
│   │   ├── core/
│   │   │   ├── config.py        # Configuration (database, model paths, DeepSeek, etc.)
│   │   │   ├── db.py            # Database connection
│   │   │   └── security.py      # Password hashing, JWT
│   │   ├── models/              # Data models: PhoneDetail, PhoneComment, User
│   │   ├── schemas/             # Pydantic request/response models
│   │   ├── services/            # Business services
│   │   │   ├── aspect_service.py
│   │   │   ├── sentiment_inference_service.py
│   │   │   ├── sentiment_training_service.py
│   │   │   ├── text_preprocess_service.py
│   │   │   ├── analytics_service.py
│   │   │   ├── import_service.py
│   │   │   ├── translation_service.py
│   │   │   └── chinese_dataset_service.py    # Chinese dataset service
│   │   └── utils/               # Utilities: text_normalizer, slang_dict, aspect_keywords, text_scoring, etc.
│   ├── artifacts/
│   │   ├── models/              # Sentiment models: sentiment_vectorizer.pkl, sentiment_classifier.pkl, chinese_sgd_vectorizer.pkl, chinese_sgd_classifier.pkl
│   │   ├── logs/                # Training logs: train_metrics.json, chinese_sgd_train_metrics.json
│   │   └── figures/             # Training charts: loss_curve.png, confusion_matrix.png
│   ├── datasets/                # Datasets: Amazon_Unlocked_Mobile.xlsx, Chinese-text-sentiment-classification-dataset-master/
│   ├── scripts/
│   │   ├── train_sentiment_model.py
│   │   ├── import_amazon_reviews.py
│   │   └── init_db.py
│   ├── main.py
│   ├── requirements.txt
│   └── .env.example
├── frontend/
│   ├── src/
│   │   ├── api/                 # API wrappers: auth, analyze, analytics, phones
│   │   ├── components/          # Components: AppShell, AspectGrid, SentimentPill, etc.
│   │   ├── pages/               # Pages: AuthPage, AnalysisPage, PhonesPage, AnalyticsPage
│   │   ├── router/
│   │   ├── stores/
│   │   └── styles/
│   ├── package.json
│   └── vite.config.js
├── docker/
│   └── docker-compose.yaml      # MySQL 8 service
└── docs/
    ├── requirements.txt
    ├── project_documentation.md
    └── project说明文档.md
```

---

## 4. Core Modules and Algorithm Implementation

### 4.1 English Review Preprocessing

**Modules**: `TextPreprocessService`, `text_normalizer`, `slang_dict`

**Process**:

1. Convert to lowercase, remove HTML, URLs, and non-text symbols.
2. Expand contractions (e.g., don't → do not).
3. Merge repeated characters (e.g., goooood → good).
4. Replace slang (e.g., gr8 → great).

**Input**: Raw English review text.  
**Output**: Normalized English text.

### 4.2 Overall Sentiment Classification

**Modules**: `SentimentTrainingService`, `SentimentInferenceService`, `HybridTextVectorizer`

**Data Source**: Kaggle public dataset [Amazon Reviews: Unlocked Mobile Phones](https://www.kaggle.com/datasets/PromptCloudHQ/amazon-reviews-unlocked-mobile-phones/data), local path `backend/datasets/Amazon_Unlocked_Mobile.xlsx`. Training data is built via `ImportService.build_training_dataframe()`. Rating mapping: 1-2 stars → negative, 3 stars → neutral, 4-5 stars → positive.

**Features**:

- Word n-grams (1,2), character n-grams (3,5).
- Statistical features: log_token_count, unique_ratio, positive_count, negative_count, negation_count, contrast_count, aspect_hit_count, positive_ratio, negative_ratio, sentiment_balance.

**Model**: `SGDClassifier(loss="log_loss", class_weight="balanced")`, multi-round online learning.

**Training Entry**: `python backend/scripts/train_sentiment_model.py --epochs 50`

**Inference**: Load `sentiment_vectorizer.pkl` and `sentiment_classifier.pkl`, vectorize preprocessed text and predict. Falls back to lexicon-based rule prediction if models are not loaded.

**Current Training Results** (Example): best_f1 ≈ 0.78, best_epoch=50, accuracy ≈ 0.90; negative/positive perform well, neutral relatively weak.

### 4.3 Chinese Sentiment Analysis Model

**Modules**: `ChineseDatasetService`, `SentimentTrainingService`, `SentimentInferenceService`

**Data Source**: Chinese sentiment classification dataset (JD.com product reviews), local path `backend/datasets/Chinese-text-sentiment-classification-dataset-master/`.

**Data Format**: CSV file with two columns:
- `raw_label`: Sentiment label (-1 for negative, 1 for positive)
- `review_text`: Raw review text

**Processing Flow**:
1. Read CSV file with `utf-8-sig` encoding
2. Remove null rows and empty text
3. Preprocess text using `TextPreprocessService.clean_text()`
4. Map labels to `positive` and `negative`

**Model**: `SGDClassifier(loss="log_loss", class_weight="balanced")`, same architecture as English model.

**Model Files**:
- Vectorizer: `chinese_sgd_vectorizer.pkl`
- Classifier: `chinese_sgd_classifier.pkl`

**Training Entry**: `python backend/scripts/train_chinese_sentiment_model.py`

**Inference**: Automatically select corresponding model based on input text language.

### 4.4 Six-Dimensional Fine-Grained Analysis

**Modules**: `AspectService`, `aspect_keywords`, `text_scoring`

**Six Dimensions**: performance, camera, battery, system, price, after-sales.

**Implementation**:

1. **Model**: Call model API to return six-dimensional JSON, parse and populate results.
2. **Rule-Based**: Match sentences by dimension keywords, score matched sentences using sentiment lexicon; `not mentioned` if no match.

**Input**: Review text, overall sentiment label.  
**Output**: List of six dimensions, each containing aspect, sentiment (positive/negative/not mentioned), confidence, evidence.

### 4.5 Brand/Phone Review Statistics

**Module**: `AnalyticsService`

**Process**: Query reviews by brand or phone ID → Call `AspectService.analyze_text(prefer_llm=False)` for each review → Aggregate overall and six-dimensional counts → Return distribution and sample list.

---

## 5. Database Design

### 5.1 Table Structure Overview

This project uses MySQL database with three core tables:

**1. User Table (`user`)**
- Stores system user information
- Fields: id, username, email, password_hash, is_admin, is_active, created_at, updated_at

**2. Phone Detail Table (`phone_detail`)**
- Stores phone details and ratings
- Fields: id, phone_id, brand, model, image_url, price, total_score, review_count, cpu, front_camera, rear_camera, ram, battery, screen_size, screen_resolution, dimension scores

**3. Review Table (`phone_comment`)**
- Stores user reviews for phones
- Fields: id, phone_id, username, score, comment_time, purchase_time, purchase_location, purchase_price, pros, cons, content

### 5.2 Table Relationships

- `phone_detail` and `phone_comment`: One-to-many relationship, one phone can have multiple reviews
- `user` table: Independent table for system user management

### 5.3 Index Design

- `user.username`: Unique index for fast user lookup
- `phone_detail.brand`, `phone_detail.model`, `phone_detail.ram`: Accelerate brand, model, and RAM filtering
- `phone_comment.phone_id`, `phone_comment.comment_time`: Accelerate review queries by phone and time range

---

## 6. Key APIs and Core Logic

### 6.1 Single Review Analysis

**API**: `POST /api/analyze`

**Request Body**: `{ "text": "review content", "include_translation": false }`

**Logic**:

1. Automatically detect text language (Chinese/English).
2. Select corresponding sentiment analysis model based on language:
   - Chinese: Use Chinese model `chinese_sgd_classifier.pkl`
   - English: Use English model `sentiment_classifier.pkl`
3. `SentimentInferenceService.predict` returns overall_sentiment, confidence, probabilities.
4. `AspectService.analyze_text` returns six-dimensional results.
5. If `include_translation=true`, call `TranslationService` to return translation.

**Response**: `original_text`, `cleaned_text`, `overall_sentiment`, `confidence`, `probabilities`, `aspects`, `translation`.

### 6.2 Brand/Phone Statistics

**API**: `GET /api/analytics/brand/{brand}`, `GET /api/analytics/phone/{phone_id}`

**Logic**: `AnalyticsService.get_brand_summary` / `get_phone_summary` queries reviews, analyzes each and aggregates.

**Response**: `target_type`, `target_value`, `total_comments`, `overall_distribution`, `aspect_distribution`, `samples`.

### 6.3 Authentication

**API**: `POST /api/auth/login`, `POST /api/auth/register`

**Logic**: `AuthService` uses `pbkdf2_sha256` for password verification and issues JWT. Single analysis and statistics APIs require `Authorization: Bearer <token>`.

---

## 7. Main Interaction Flow

1. **Login**: `/auth` → Login/Register → Get token → Store in Pinia → Redirect to `/analysis`.
2. **Single Analysis**: `/analysis` → Input review → Click analyze → `POST /api/analyze` → Display overall sentiment, confidence, six dimensions, optional translation.
3. **Brand Statistics**: `/analytics` → Select brand → `GET /api/analytics/brand/{brand}` → Display overall sentiment chart, six-dimensional chart, review samples.
4. **Phone List**: `/phones` → Phone list with filtering → Click phone to view details → View phone review statistics.

---

## 8. Requirements Implementation Mapping

| Requirement | Implementation Location |
|-------------|------------------------|
| Input single review, generate results and fine-grained dimension analysis | `POST /api/analyze`, `AnalysisPage.vue` |
| Add fine-grained dimension analysis when viewing brand phone reviews | `GET /api/analytics/brand/{brand}`, `AnalyticsPage.vue` |
| Keep overall positive, negative, neutral statistics | `AnalyticsService._build_summary`, `overall_distribution` |
| Six dimensions: performance, camera, battery, system, price, after-sales | `AspectService`, `ASPECT_KEYWORDS` |
| English review preprocessing (colloquial, slang, noise) | `TextPreprocessService`, `text_normalizer`, `slang_dict` |
| Model optimization (slang, neutral recognition) | `HybridTextVectorizer` statistical features, `class_weight="balanced"` |
| All English pages | Frontend copy, API messages are all in English |
| Support Chinese review sentiment analysis | `ChineseDatasetService`, Chinese model training script, automatic language detection |

---

## 9. Running and Usage

### 9.1 Environment Requirements

- Python 3.12
- Node.js 18+
- Docker (for MySQL)

### 9.2 Installation and Startup

**1. Start MySQL**

```bash
cd docker
docker-compose up -d
```

**2. Prepare Dataset**

Download dataset from [Kaggle - Amazon Reviews: Unlocked Mobile Phones](https://www.kaggle.com/datasets/PromptCloudHQ/amazon-reviews-unlocked-mobile-phones/data), place Excel file in `backend/datasets/` and rename to `Amazon_Unlocked_Mobile.xlsx`.

**3. Backend**

```bash
cd backend
cp .env.example .env
# Edit .env, configure DEEPSEEK_API_KEY
pip install -r requirements.txt
python scripts/init_db.py
python scripts/import_amazon_reviews.py
# Model already trained, no need to run again
python scripts/train_sentiment_model.py --epochs 50
uvicorn main:app --reload --host 0.0.0.0 --port 8000
```

**4. Frontend**

```bash
cd frontend
pnpm install
pnpm dev
```

Access `http://localhost:5173`, default redirect to `/auth`, login and enter `/analysis`.

### 9.3 Basic Usage

1. Register/login and enter analysis page.
2. Paste English or Chinese mobile phone review in input box, click analyze, view overall sentiment and six-dimensional results.
3. Go to Analytics page, select brand, view overall sentiment and six-dimensional statistics for that brand's reviews.
4. Go to Phones page, browse phone list, click phone to view phone review statistics.

---

## 10. Training Outputs

### 10.1 English Model Outputs

- **Models**: `backend/artifacts/models/sentiment_vectorizer.pkl`, `sentiment_classifier.pkl`
- **Logs**: `backend/artifacts/logs/train_metrics.json` (includes epoch details, best_f1, best_epoch_report)
- **Charts**: `backend/artifacts/figures/loss_curve.png`, `confusion_matrix.png`, `english_sgd_*.png`

### 10.2 Chinese Model Outputs

- **Models**: `backend/artifacts/models/chinese_sgd_vectorizer.pkl`, `chinese_sgd_classifier.pkl`
- **Logs**: `backend/artifacts/logs/chinese_sgd_train_metrics.json` (includes epoch details, best_f1, best_epoch_report)
- **Charts**: `backend/artifacts/figures/chinese_sgd_confusion_matrix.png`, `chinese_sgd_f1_curve.png`, `chinese_sgd_loss_curve.png`, `chinese_sgd_precision_curve.png`, `chinese_sgd_recall_curve.png`

**Training Output**: During training, the terminal outputs each epoch, train_loss, val_loss, accuracy, precision, recall, f1, duration, and best_model_saved prompt.