from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.orm import Session
from pydantic import BaseModel
from typing import List

from app import models, schemas
from app.db.session import get_db

router = APIRouter(prefix="/api/auth", tags=["auth"])

# Request/Response Schemas for Auth
class LoginRequest(BaseModel):
    username: str
    password: str = "password" # 簡易版なので固定か任意

class LoginResponse(BaseModel):
    id: int
    username: str

class UserHistoryResponse(BaseModel):
    created_discussions: List[schemas.DiscussionOut]
    participated_discussions: List[schemas.DiscussionOut]

import hashlib

def hash_password(password: str) -> str:
    return hashlib.sha256(password.encode()).hexdigest()

@router.post("/register", response_model=LoginResponse)
def register(req: LoginRequest, db: Session = Depends(get_db)):
    """
    ユーザー新規登録.
    """
    existing_user = db.query(models.User).filter(models.User.username == req.username).first()
    if existing_user:
        raise HTTPException(status_code=400, detail="Username already registered")
    
    user = models.User(username=req.username, hashed_password=hash_password(req.password))
    db.add(user)
    db.commit()
    db.refresh(user)
    
    return LoginResponse(id=user.id, username=user.username)

@router.post("/login", response_model=LoginResponse)
def login(req: LoginRequest, db: Session = Depends(get_db)):
    """
    ログイン. パスワードを検証する。
    """
    user = db.query(models.User).filter(models.User.username == req.username).first()
    if not user:
        raise HTTPException(status_code=400, detail="User not found")
    
    if user.hashed_password != hash_password(req.password):
        # 既存データのパスワード互換性（"hashed_password"や"password"など適当な値が入っている場合への対応は省略）
        # 完全一致のみチェック
        raise HTTPException(status_code=400, detail="Incorrect password")
    
    return LoginResponse(id=user.id, username=user.username)

@router.get("/users/{user_id}/history", response_model=UserHistoryResponse)
def get_user_history(user_id: int, db: Session = Depends(get_db)):
    """
    ユーザーの活動履歴（作成したスレッド、コメントしたスレッド）を取得する。
    """
    # 1. 作成したスレッド
    created = db.query(models.Discussion).filter(models.Discussion.user_id == user_id).all()
    
    # 2. コメントしたスレッド（重複排除）
    # コメントから discussion_id を集めて、Discussionを取得
    commented_discussions = db.query(models.Discussion).join(models.Comment).filter(models.Comment.user_id == user_id).distinct().all()
    
    return UserHistoryResponse(
        created_discussions=[schemas.DiscussionOut.from_orm(d) for d in created],
        participated_discussions=[schemas.DiscussionOut.from_orm(d) for d in commented_discussions]
    )
