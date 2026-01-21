"""
backend/app/schemas/schemas.py

【このファイルの役割】
APIがやり取りする「データの型（フォーマット）」を定義するファイルです。
Pydanticというライブラリを使って、入力データのチェック（バリデーション）や、出力データの整形を行います。

データベースのモデル（models.py）と似ていますが、役割が異なります。
- models.py: データベースの中身（保存用）
- schemas.py: APIの入力・出力（通信用）

例えば、パスワードなどは models にはありますが、APIで返す schemas には含めない（隠す）といった制御ができます。
"""

from pydantic import BaseModel
from typing import List, Optional, Union
from datetime import datetime

# --- 議論（Discussion）関連のデータ型 ---

class DiscussionCreate(BaseModel):
    """議論を作成するときにフロントエンドから送られてくるデータ"""
    title: str       # タイトル（必須）
    law_id: str      # 法令ID（必須）
    law_title: str   # 法令名（必須）
    user_id: int     # 作成ユーザーID

class DiscussionOut(BaseModel):
    """APIがクライアントに返す議論データ"""
    id: int
    title: str
    law_id: str
    law_title: Optional[str] = None # Noneになる可能性もある場合は Optional
    user_id: int
    created_at: datetime  # datetime型に変更

    class Config:
        # データベースのモデル（ORMオブジェクト）から自動で値を読み取る設定
        from_attributes = True

class TimelineResponse(BaseModel):
    """タイムラインAPIのレスポンス全体"""
    discussions: List[DiscussionOut] # DiscussionOutのリストを含む

# --- 法令検索・ツリー関連のデータ型 ---

class LawTreeItem(BaseModel):
    """法令ツリーの1要素"""
    id: str
    name: str 
    type: str # "category" か "law" か
    children: List['LawTreeItem'] = [] # 子要素（再帰的構造）

class NewsItem(BaseModel):
    """ニュース項目のデータ"""
    id: Union[int, str]
    title: str
    summary: str
    image_url: Optional[str] = None
    related_laws: List[str]
    related_discussions: List[DiscussionOut] = []

class NewsAnalysisRequest(BaseModel):
    """ニュース解析APIへのリクエストボディ"""
    title: str
    summary: str

# --- 掲示板（スレッド・投稿）関連のデータ型 ---

class ThreadCreate(BaseModel):
    """スレッド作成時の入力データ"""
    title: str
    law_id: str
    law_title: str # Added
    user_name: str = "名無しさん" # デフォルト値

class PostCreate(BaseModel):
    """投稿作成時の入力データ"""
    content: str
    user_name: str = "名無しさん"

class ChatMessage(BaseModel):
    """チャット機能用"""
    role: str
    content: str
