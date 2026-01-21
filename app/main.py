"""
backend/app/main.py

【このファイルの役割】
このファイルは、APIサーバー（FastAPIアプリケーション）の「玄関口」です。
サーバーが起動するときに最初に読み込まれ、全体の設定やルーティング（URLと処理の対応付け）を行います。

【主な処理】
1. FastAPIアプリの作成
2. CORS（オリジン間リソース共有）の設定
   - フロントエンド（Next.js）とバックエンドが別のポートで動いているため、通信を許可する設定が必要です。
3. データベースの初期化
   - 起動時にテーブルがなければ自動作成します。
4. ルーター（APIの機能ごとのまとまり）の登録
   - laws, discussions, news, system, auth などの機能をアプリに組み込みます。
"""
from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware
from dotenv import load_dotenv
import os

# 環境変数を .env ファイルから読み込みます
load_dotenv()

# データベースモデルの定義を読み込みます
import app.models.models as models
# データベース接続エンジンを読み込みます
from app.db.session import engine
# APIのルーター（機能群）をまとめたものを読み込みます
from app.api.v1.api import api_router

# --- データベースの初期化 ---
# 定義されたモデル（User, Discussionなど）に基づいて、データベース上にテーブルを作成します。
# 既にテーブルがある場合は何もしません。
models.Base.metadata.create_all(bind=engine)

# --- アプリケーションの定義 ---
# FastAPIのインスタンスを作成します。これがサーバー本体になります。
app = FastAPI(
    title="Hourei SNS API", 
    description="法令SNSのバックエンドAPIです。法的な議論や検索機能を提供します。"
)

# --- CORS設定 (Security) ---
# 開発中は全てのアクセス元（"*"）を許可しています。
# 本番環境では、フロントエンドのドメインだけを許可するように変更するのが一般的です。
origins = ["*"]

app.add_middleware(
    CORSMiddleware,
    allow_origins=origins,    # 許可するオリジン（ドメイン）
    allow_credentials=True,   # Cookieなどの認証情報の送信を許可するか
    allow_methods=["*"],      # 許可するHTTPメソッド（GET, POST, PUTなど全部）
    allow_headers=["*"],      # 許可するHTTPヘッダー
)

# --- ルーターの登録 ---
# 機能ごとに分割されたAPI定義（api_router）を、このアプリに登録します。
# これにより、/api/v1/laws/... や /api/v1/discussions/... といったURLが有効になります。
app.include_router(api_router)

# --- 起動設定 ---
# このファイルが直接実行された場合（python app/main.py）の起動コマンドです。
# ただし、通常は `uvicorn app.main:app` コマンドで起動するため、ここは予備的な記述です。
if __name__ == "__main__":
    import uvicorn
    # host="0.0.0.0" は外部からのアクセスを許可、port=8000 で起動
    uvicorn.run(app, host="0.0.0.0", port=8000)
