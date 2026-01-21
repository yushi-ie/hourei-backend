# 法令SNS バックエンド API

このバックエンドは、法令SNSアプリケーションのAPIを提供します。
FastAPIを使用し、以下の機能を統合しています：
- **e-Gov法令API**: 法令データの検索と詳細取得
- **OpenAI API**: AI法務アシスタント、ニュースの関連法令解析
- **NewsAPI**: 法的ニュースの取得
- **SQLite (SQLAlchemy)**: ユーザー情報、議論、掲示板データの永続化

## 環境設定 (.env)

開発には以下の環境変数が必要です。`backend/.env` ファイルを作成して設定してください。

```ini
OPENAI_API_KEY=sk-...           # AIチャット・解析用
NEWS_API_KEY=...                # NewsAPI用 (https://newsapi.org)
DATABASE_URL=sqlite:///./hourei_app.db
SECRET_KEY=...                  # セキュリティ用 (任意)
```

## サーバーの起動

```bash
cd backend
# 仮想環境の有効化 (推奨)
source .venv/bin/activate
# 起動
python -m uvicorn app.main:app --reload --host 0.0.0.0 --port 8000
```

---

## API エンドポイント一覧

### 1. 認証 (Auth)
ユーザー登録、ログイン、セッション管理を行います。

| メソッド | エンドポイント | 説明 |
|:---|:---|:---|
| `POST` | `/api/auth/register` | 新規ユーザー登録。 |
| `POST` | `/api/auth/login` | ログイン（ハッシュ化パスワード検証）。 |
| `GET` | `/api/auth/users/{id}/history` | ユーザーの投稿・作成履歴を取得。 |

### 2. AI アシスタント
OpenAIを活用した法務アシスタント機能です。

| メソッド | エンドポイント | 説明 |
|:---|:---|:---|
| `POST` | `/api/ai/chat` | ユーザーの質問に対し、法的な解説と関連法令を返答します。 |

### 3. 法令データ (Laws)
e-Gov法令API (v2) をラップして提供します。

| メソッド | エンドポイント | 説明 |
|:---|:---|:---|
| `GET` | `/laws/search` | キーワード検索 (`?keyword=...`) |
| `GET` | `/laws/detail/{law_id}` | 法令の条文・目次構造の詳細取得。 |
| `GET` | `/laws/tree` | 法令カテゴリツリーの取得。 |

### 4. ニュース (News)
法的ニュースの取得と解析。

| メソッド | エンドポイント | 説明 |
|:---|:---|:---|
| `GET` | `/api/news` | 最新の法関連ニュースを取得し、議論と紐付けて返します。 |
| `POST` | `/api/news/analyze` | ニュース記事から関連法令をAI解析します。 |

### 5. 掲示板 & 議論 (Discussion)
法令ごとのスレッド型掲示板機能。

| メソッド | エンドポイント | 説明 |
|:---|:---|:---|
| `GET` | `/api/discussion/threads` | スレッド一覧取得 (`?law_id=...`) |
| `POST` | `/api/discussion/threads` | 新規スレッド作成。条文選択からの作成も対応。 |
| `GET` | `/api/discussion/threads/{id}/posts` | スレッド内のレス一覧取得。 |
| `POST` | `/api/discussion/threads/{id}/posts` | レス投稿。**ログイン必須**。 |

### 6. その他
| メソッド | エンドポイント | 説明 |
|:---|:---|:---|
| `GET` | `/health` | ヘルスチェック。 |
