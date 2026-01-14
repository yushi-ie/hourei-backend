# 法令SNS バックエンド API

このバックエンドは、法令SNSアプリケーションのAPIを提供します。法令データの検索と取得のためにe-Gov法令API (v2) を統合し、ユーザーの議論や掲示板機能のためにローカルデータベースを管理します。

## システム エンドポイント

| メソッド | エンドポイント | 説明 |
|:---|:---|:---|
| `GET` | `/` | ルートエンドポイント（ウェルカムメッセージ）。 |
| `GET` | `/health` | ヘルスチェック。`{"status": "ok"}` を返します。 |

## 法令データ API (e-Gov 連携)

e-Gov法令API v2をラップし、検索機能と詳細な法令情報を提供します。

| メソッド | エンドポイント | 説明 | クエリパラメータ |
|:---|:---|:---|:---|
| `GET` | `/laws/search` | キーワードで法令を検索します。 | `keyword` (必須), `offset` |
| `GET` | `/laws/tree` | 法令カテゴリツリーを取得します。 | `category` (任意: 指定した場合、そのカテゴリ内の法令を返します) |
| `GET` | `/api/laws/{law_id}` | 詳細な法令データ（条文と構造）を取得します。 | パスパラメータ: `law_id` |
| `GET` | `/laws/detail/{law_id}` | `/api/laws/{law_id}` のエイリアスです。 | パスパラメータ: `law_id` |

## 議論タイムライン (データベース)

法令に関する一般的な議論（タイムライン表示）を管理します。

| メソッド | エンドポイント | 説明 | データ / モデル |
|:---|:---|:---|:---|
| `GET` | `/api/timeline` | 最新の議論一覧を取得します。 | 返り値: `TimelineResponse` |
| `POST` | `/api/discussions` | 新しい議論トピックを作成します。 | Body: `DiscussionCreate` |
| `GET` | `/api/laws/{law_id}/discussions` | 特定の法令に関する議論を取得します。 | パスパラメータ: `law_id` |

## 掲示板 (5ちゃんねる風)

各法令ごとのスレッド形式の議論を管理します。

| メソッド | エンドポイント | 説明 | クエリパラメータ / Body |
|:---|:---|:---|:---|
| `GET` | `/api/discussion/threads` | 法令のスレッド一覧を取得します。 | `law_id` (必須) |
| `POST` | `/api/discussion/threads` | 新しいスレッドを作成します。 | Body: `ThreadCreate` |
| `GET` | `/api/discussion/threads/{id}/posts` | スレッド内のレスを取得します。 | パスパラメータ: `id` (thread_id) |
| `POST` | `/api/discussion/threads/{id}/posts` | スレッドにレスを投稿します。 | Body: `PostCreate` |

## モック / その他機能

UI機能のためのモックデータなどを提供するエンドポイントです。

| メソッド | エンドポイント | 説明 |
|:---|:---|:---|
| `POST` | `/discussion/chat` | AIチャットのモックレスポンス。 |
| `GET` | `/api/news` | 法的ニュースのモックデータ。 |
| `GET` | `/user/me` | ユーザープロフィールのモック。 |

## サーバーの起動方法

```bash
# 自動リロード有効で起動
python -m uvicorn main:app --reload --host 0.0.0.0 --port 8000
```
