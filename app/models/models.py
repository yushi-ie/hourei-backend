"""
backend/app/models/models.py

【このファイルの役割】
データベースの「設計図」にあたるファイルです。
Pythonのクラスとして「テーブル」を定義します（ORM: Object-Relational Mapping と呼ばれる仕組み）。

【定義しているテーブル】
1. User (users): アプリを利用するユーザー
2. Discussion (discussions): 「憲法9条について」などの議論トピック（スレッド）
3. Comment (comments): 議論に対する個別の投稿（レス）

それぞれのクラスが1つのテーブルに対応し、変数が「カラム（列）」に対応します。
"""

from sqlalchemy import Column, Integer, String, Text, ForeignKey, DateTime
from sqlalchemy.orm import relationship
from app.db.session import Base
import datetime

# --- ユーザーテーブル (User) ---
class User(Base):
    """
    ユーザー情報を管理するテーブル。
    """
    __tablename__ = "users" # 実際のデータベース上でのテーブル名

    id = Column(Integer, primary_key=True, index=True) # ID: 1, 2, 3... と自動で増える番号
    username = Column(String, unique=True, index=True) # ユーザー名: 重複不可(unique=True)
    hashed_password = Column(String) # パスワード: そのままではなく暗号化(ハッシュ化)して保存します

    # --- リレーション（関連付け） ---
    # ユーザーが書いた「議論」や「コメント」に簡単にアクセスできるようにするための設定
    discussions = relationship("Discussion", back_populates="author")
    comments = relationship("Comment", back_populates="author")

# --- 議論テーブル (Discussion) ---
class Discussion(Base):
    """
    議論のトピック（スレッド）を管理するテーブル。
    1つの法令に紐づいて作成されます。
    """
    __tablename__ = "discussions"

    id = Column(Integer, primary_key=True, index=True)
    title = Column(String, index=True) # 議論のタイトル
    
    # どの法令についての議論か？ (e.g., "1946CONSTITUTION")
    law_id = Column(String, index=True) 
    
    # その時点での法令タイトル（スナップショットとして保存しておく）
    law_title = Column(String)
    
    # 作成日時 (デフォルトで現在時刻が入る)
    created_at = Column(DateTime, default=datetime.datetime.utcnow)
    
    # --- 外部キー (Foreign Key) ---
    # 誰が作ったか？ (Userテーブルのidが入る)
    user_id = Column(Integer, ForeignKey("users.id"))

    # --- リレーション ---
    # この議論を作ったユーザー情報へのリンク
    author = relationship("User", back_populates="discussions")
    # この議論についたコメント一覧へのリンク
    comments = relationship("Comment", back_populates="discussion")

# --- コメントテーブル (Comment) ---
class Comment(Base):
    """
    議論に対する個別の発言（レス）を管理するテーブル。
    """
    __tablename__ = "comments"

    id = Column(Integer, primary_key=True, index=True)
    content = Column(Text) # コメント本文（長い文章も入るようにText型）
    created_at = Column(DateTime, default=datetime.datetime.utcnow)
    
    # --- 外部キー ---
    # どの議論へのコメントか？
    discussion_id = Column(Integer, ForeignKey("discussions.id"))
    # 誰が書いたか？
    user_id = Column(Integer, ForeignKey("users.id"))

    # --- リレーション ---
    discussion = relationship("Discussion", back_populates="comments")
    author = relationship("User", back_populates="comments")
