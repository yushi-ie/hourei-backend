"""
backend/app/api/v1/endpoints/discussions.py

【このファイルの役割】
「議論（Discussion）」や「掲示板」に関するAPIを定義しています。
ユーザーが作成したデータ（投稿、スレッド）をデータベースに保存したり読み出したりします。

【提供するエンドポイント】
- GET /api/timeline: 最新の議論タイムライン
- POST /api/discussions: 新しい議論の作成
- GET /api/discussion/threads: 特定の法令に関するスレッド一覧
- POST /api/discussion/threads/{id}/posts: スレッドへの書き込み
"""

from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.orm import Session
from typing import List

from app import models, schemas
from app.db.session import get_db

router = APIRouter(prefix="/api", tags=["discussions"])

# --- タイムライン機能 ---

@router.get("/timeline", response_model=schemas.TimelineResponse)
@router.get("/timeline_list") # 別名
def get_timeline(db: Session = Depends(get_db)):
    """
    【タイムライン取得】
    データベースから全ての議論を取得し、新しい順に並べて返します。
    """
    # models.Discussionテーブルから、作成日(created_at)の降順(desc)で全件(.all)取得
    discussions = db.query(models.Discussion).order_by(models.Discussion.created_at.desc()).all()
    
    res = []
    for d in discussions:
        # DBのデータをAPI返却用の形（Schema）に変換
        res.append(schemas.DiscussionOut(
            id=d.id,
            title=d.title,
            law_id=d.law_id,
            law_title=d.law_title,
            user_id=d.user_id,
            created_at=d.created_at.isoformat() # 日付を文字列に変換
        ))
    return schemas.TimelineResponse(discussions=res)

@router.post("/discussions", response_model=schemas.DiscussionOut)
def create_discussion(discussion: schemas.DiscussionCreate, db: Session = Depends(get_db)):
    """
    【議論の作成】
    新しい議論トピックを保存します。
    ユーザーが存在しない場合は、簡易的に自動作成するロジックが含まれています（開発用）。
    """
    # ユーザーIDからユーザーを検索
    user = db.query(models.User).filter(models.User.id == discussion.user_id).first()
    
    # ユーザーがいなければ自動で仮作成（本来は登録画面で行うべきですが、簡単のため）
    if not user:
        user = models.User(username=f"User{discussion.user_id}", hashed_password="pw")
        db.add(user)
        db.commit()      # 確定
        db.refresh(user) # ID等の自動生成値を取得

    # 議論データの作成（DBモデルのインスタンス化）
    new_d = models.Discussion(
        title=discussion.title,
        law_id=discussion.law_id,
        law_title=discussion.law_title,
        user_id=discussion.user_id
    )
    # DBに追加して保存
    db.add(new_d)
    db.commit()
    db.refresh(new_d)
    
    # 作成されたデータを返す
    return schemas.DiscussionOut(
        id=new_d.id,
        title=new_d.title,
        law_id=new_d.law_id,
        law_title=new_d.law_title,
        user_id=new_d.user_id,
        created_at=new_d.created_at.isoformat()
    )

@router.get("/laws/{law_id}/discussions")
def get_law_discussions(law_id: str, db: Session = Depends(get_db)):
    """
    特定の法令IDに関連する議論だけを取得します。
    """
    discussions = db.query(models.Discussion).filter(models.Discussion.law_id == law_id).all()
    res = []
    for d in discussions:
        res.append(schemas.DiscussionOut(
            id=d.id,
            title=d.title,
            law_id=d.law_id,
            law_title=d.law_title,
            user_id=d.user_id,
            created_at=d.created_at.isoformat()
        ))
    return {"discussions": res}

# --- 掲示板（スレッド）機能 ---

@router.get("/discussion/threads")
def get_threads(law_id: str, db: Session = Depends(get_db)):
    """
    法令ごとのスレッド一覧を取得します。
    現在は簡単のため「議論(Discussion)」をスレッドとして扱っています。
    """
    threads = db.query(models.Discussion).filter(models.Discussion.law_id == law_id).all()
    return [{
        "id": t.id,
        "title": t.title,
        "post_count": len(t.comments), # 紐づくコメントの数をカウント
        "created_at": t.created_at.strftime("%Y-%m-%d %H:%M")
    } for t in threads]

@router.post("/discussion/threads")
def create_thread(thread: schemas.ThreadCreate, db: Session = Depends(get_db)):
    """
    新しいスレッドを作成します。
    """
    # 名前からユーザーを探す（簡易的な匿名掲示板風ロジック）
    user = db.query(models.User).filter(models.User.username == thread.user_name).first()
    if not user:
        # 初めての名前なら新規ユーザーとして登録
        user = models.User(username=thread.user_name, hashed_password="pw")
        db.add(user)
        db.commit()
        db.refresh(user)

    new_d = models.Discussion(
        title=thread.title,
        law_id=thread.law_id,
        law_title=thread.law_title, # フロントエンドから受け取ったタイトルを使用
        user_id=user.id
    )
    db.add(new_d)
    db.commit()
    db.refresh(new_d)
    return {"status": "ok", "id": new_d.id}

@router.get("/discussion/threads/{thread_id}/posts")
def get_posts(thread_id: int, db: Session = Depends(get_db)):
    """
    スレッド（Discussion）内のレス（Comment）一覧を取得します。
    """
    posts = db.query(models.Comment).filter(models.Comment.discussion_id == thread_id).all()
    return [{
        "id": p.id,
        "content": p.content,
        "user_name": p.author.username if p.author else "名無し",
        "created_at": p.created_at.strftime("%Y-%m-%d %H:%M")
    } for p in posts]

@router.post("/discussion/threads/{thread_id}/posts")
def create_post(thread_id: int, post: schemas.PostCreate, db: Session = Depends(get_db)):
    """
    スレッドに新しいレスを投稿します。
    """
    # 名前からユーザーを探す（簡易的な匿名掲示板風ロジック）
    user = db.query(models.User).filter(models.User.username == post.user_name).first()
    if not user:
        # 初めての名前なら新規ユーザーとして登録
        user = models.User(username=post.user_name, hashed_password="pw")
        db.add(user)
        db.commit()
        db.refresh(user)
        
    new_c = models.Comment(
        content=post.content,
        discussion_id=thread_id,
        user_id=user.id
    )
    db.add(new_c)
    db.commit()
    return {"status": "ok"}
