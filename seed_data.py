"""
backend/seed_data.py

【このプログラムの概要】
このスクリプトは、開発用の「テストデータ」をデータベースに初期投入（シード）するためのプログラムです。
これを実行することで、ユーザー登録や投稿を手動で行わなくても、
最初からユーザー、議論、コメントが入った状態でアプリの動作確認ができるようになります。

【主な機能】
1. データベースのテーブル作成（まだ存在しない場合）
2. テスト用ユーザーの作成（3名）
3. テスト用議論（Discussion）の作成（2件）
4. テスト用コメントの作成（3件）

【使い方】
ターミナルで `backend` ディレクトリに移動し、以下のコマンドを実行します：
$ python3 seed_data.py

※ すでにデータが存在する場合は、重複を防ぐためにデータの追加はスキップされます。
"""

# DB接続用の設定（セッション作成ツールとエンジン）をインポート
# app.db.session は、データベースとの接続を管理するファイルです
from app.db.session import SessionLocal, engine

# データベースのテーブル構造（モデル）をインポート
# app.models.models には User, Discussion, Comment などの定義が書かれています
import app.models.models as models
from app.models.models import User, Discussion, Comment

import datetime

# --- テーブルの作成 ---
# まだデータベース上にテーブルがない場合、モデル定義に基づいて自動作成します。
models.Base.metadata.create_all(bind=engine)

def seed():
    """
    テストデータを投入するメイン関数です。
    """
    # データベースとの通信セッションを開始します
    db = SessionLocal()
    
    # --- データの重複チェック ---
    # Userテーブルの最初の1件を取得してみます。
    # もしデータがあれば（Noneでなければ）、すでにSeed済みと判断して終了します。
    if db.query(User).first():
        print("【確認】データは既に存在します。Seedの実行をスキップしました。")
        db.close()
        return

    print("【開始】テストデータの投入を開始します...")

    # --- 1. ユーザー (User) の作成 ---
    # Userモデルのインスタンスを作成します（まだDBには保存されません）
    user1 = User(username="admin_taro", hashed_password="hashed_secret")
    user2 = User(username="law_expert_hanako", hashed_password="hashed_secret")
    user3 = User(username="student_jiro", hashed_password="hashed_secret")
    
    # db.add_all でまとめてセッションに追加し、db.commit で確定（保存）します
    db.add_all([user1, user2, user3])
    db.commit()

    # db.refresh を呼ぶことで、保存時に自動採番されたIDなどの情報をインスタンスに反映させます
    db.refresh(user1)
    db.refresh(user2)
    db.refresh(user3)
    print(f"  - ユーザーを作成しました: {user1.username}, {user2.username}, {user3.username}")

    # --- 2. 議論 (Discussion) の作成 ---
    # 法令IDなどは、実在するものやモック用IDを指定します
    d1 = Discussion(
        title="憲法第9条の解釈について",
        law_id="1946CONSTITUTION", # サンプルとしてのID
        law_title="日本国憲法",
        user_id=user1.id,          # 上で作った user1 (admin_taro) が作成者
        created_at=datetime.datetime.utcnow() - datetime.timedelta(days=2) # 2日前に投稿されたことにする
    )
    
    d2 = Discussion(
        title="著作権法のAI学習利用に関する改正",
        law_id="1970LAW048",
        law_title="著作権法",
        user_id=user2.id,          # user2 (law_expert_hanako) が作成者
        created_at=datetime.datetime.utcnow() - datetime.timedelta(days=1)
    )

    db.add_all([d1, d2])
    db.commit()
    db.refresh(d1)
    db.refresh(d2)
    print(f"  - 議論を作成しました: '{d1.title}', '{d2.title}'")

    # --- 3. コメント (Comment) の作成 ---
    # 議論に対して他のユーザーがコメントした状況を作ります
    c1 = Comment(
        content="最近の情勢を鑑みると、解釈の変更は避けられない議論だと思います。",
        discussion_id=d1.id,      # d1（憲法の議論）へのコメント
        user_id=user2.id,         # user2 がコメント
        created_at=datetime.datetime.utcnow() - datetime.timedelta(days=2, hours=23)
    )
    
    c2 = Comment(
        content="そもそも条文を変えるべきという意見もありますね。",
        discussion_id=d1.id,      # これも d1 へのコメント
        user_id=user3.id,         # user3 (student_jiro) がコメント
        created_at=datetime.datetime.utcnow() - datetime.timedelta(days=2, hours=20)
    )

    c3 = Comment(
        content="30条の4ですね。非享受利用についての解釈がポイントになりそうです。",
        discussion_id=d2.id,      # d2（著作権法の議論）へのコメント
        user_id=user1.id,         # user1 がコメント
        created_at=datetime.datetime.utcnow() - datetime.timedelta(days=1, hours=10)
    )

    db.add_all([c1, c2, c3])
    db.commit()
    print("  - コメントを作成しました: 3件")

    print("【完了】全てのテストデータ投入が完了しました！")
    
    # セッションを閉じます
    db.close()

# このファイル自体が実行された場合のみ seed() を呼び出します
if __name__ == "__main__":
    seed()
