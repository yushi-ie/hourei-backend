"""
backend/app/db/session.py

【このファイルの役割】
データベース（SQLite）への接続を管理するための設定ファイルです。

【主な機能】
1. エンジン (Engine) の作成: データベースファイル(hourei.db)との通信路を作ります。
2. セッション (Session) の作成: 実際にデータを読み書きするための一時的な作業領域を作ります。
3. 依存関係関数 (get_db): APIリクエストごとにセッションを作り、終わったら閉じる処理を自動化します。
"""

from sqlalchemy import create_engine
from sqlalchemy.ext.declarative import declarative_base
from sqlalchemy.orm import sessionmaker

# --- データベースの保存場所 ---
# "sqlite:///./hourei.db" は、現在のフォルダにある hourei.db というファイルを使うという意味です。
SQLALCHEMY_DATABASE_URL = "sqlite:///./hourei.db"

# --- エンジンの作成 ---
# SQLite特有の設定（check_same_thread=False）を含めてエンジンを作成します。
# これにより、複数のリクエストが同時に来ても動作するようにします。
engine = create_engine(
    SQLALCHEMY_DATABASE_URL, connect_args={"check_same_thread": False}
)

# --- セッションファクトリ ---
# データベース操作を行う「セッション」を生み出す工場（クラス）です。
# autocommit=False: 自動保存をオフにし、確実に commit() した時だけ保存されるようにします（安全のため）。
SessionLocal = sessionmaker(autocommit=False, autoflush=False, bind=engine)

# --- モデルのベースクラス ---
# 全てのデータベースモデル（Userなど）はこのクラスを継承して作ります。
Base = declarative_base()

# --- DBセッションの依存関係 (Dependency) ---
# FastAPIのエンドポイントで使用する関数です。
# `db: Session = Depends(get_db)` と書くことで、
# 1. リクエスト開始時にセッションを作成 (db = SessionLocal())
# 2. API処理を実行 (yield db)
# 3. 処理終了後に必ずセッションを閉じる (db.close())
# という流れを保証します。これにより、接続の閉じ忘れによるエラーを防ぎます。
def get_db():
    db = SessionLocal()
    try:
        yield db
    finally:
        db.close()
