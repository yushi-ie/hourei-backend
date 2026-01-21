# バックエンド開発ガイド

このプロジェクト（FastAPI）に新しい機能を追加する際の手順をまとめました。
「標準的なFastAPI構成」を採用しているため、以下の4ステップで開発を進めるのが基本です。

## 開発の4ステップ

### 1. データベースのモデルを作成 (`app/models/`)
データを保存する必要がある場合、まずは「どんなテーブルが必要か」を定義します。
- **場所**: `app/models/`
    - 小さな変更なら `models.py` に追記しても良いですし、`bookmarks.py` のように新しいファイルを作っても構いません。
    - 新しいファイルを作った場合は、`app/models/__init__.py` でインポートするのを忘れないようにしてください。

### 2. APIのデータ型（スキーマ）を定義 (`app/schemas/`)
フロントエンドとやり取りするデータの「型」を定義します（入力のチェックや、出力の整形のため）。
- **場所**: `app/schemas/`
    - `schemas.py` に追記するか、機能ごとにファイルを分けます。
    - `BaseModel` を継承してクラスを作ります。

### 3. APIエンドポイントの実装 (`app/api/v1/endpoints/`)
実際の処理（ロジック）を書きます。
- **場所**: `app/api/v1/endpoints/`
- **手順**:
    1. 新しいファイル（例: `bookmarks.py`）を作成します。
    2. `APIRouter` を使ってエンドポイント（URL）を定義します。
    3. データベース操作や計算処理を記述します。

```python
from fastapi import APIRouter, Depends
from sqlalchemy.orm import Session
from app.db.session import get_db

router = APIRouter(prefix="/bookmarks", tags=["bookmarks"])

@router.get("/")
def get_bookmarks(db: Session = Depends(get_db)):
    # ここに処理を書く
    return []
```

### 4. ルーターの登録 (`app/api/v1/api.py`)
作ったAPIをアプリ本体に「有効化」させます。
- **場所**: `app/api/v1/api.py`
- **手順**:
    1. 手順3で作ったファイルをインポートします。
    2. `api_router.include_router(...)` を追加します。

```python
from app.api.v1.endpoints import laws, discussions, bookmarks # 追加

api_router = APIRouter()
# ...
api_router.include_router(bookmarks.router) # 追加
```

---

## 開発時の確認コマンド

サーバーを起動して確認します：
```bash
# backendディレクトリで実行
python -m uvicorn app.main:app --reload
```

## フォルダ構成のおさらい

```text
backend/app/
 ├── api/v1/endpoints/ ... APIの処理（ここにファイルを追加していく）
 ├── api/v1/api.py ....... ルーターの登録場所（追加したらここも更新）
 ├── models/ ............. データベース定義
 ├── schemas/ ............ データ型定義
 └── db/ ................. データベース接続設定
```
