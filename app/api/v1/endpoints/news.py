"""
backend/app/api/v1/endpoints/news.py

【このファイルの役割】
「ニュース」機能に関連するAPIを定義しています。
現在は外部APIなどには接続せず、固定のモックデータ（ダミーデータ）を返しています。
将来的にニュースサイトのAPIと連携する場合、ここにロジックを追加します。

【提供するエンドポイント】
- GET /api/news: ニュース一覧の取得
"""

from fastapi import APIRouter
from typing import List
from app import schemas

# /api/news というURLプレフィックスでルーターを作成
router = APIRouter(prefix="/api/news", tags=["news"])
# /news というURLでもアクセスできるようにエイリアス（別名）を作成
router_alias = APIRouter(prefix="/news", tags=["news_alias"])

@router.get("", response_model=List[schemas.NewsItem])
@router_alias.get("", response_model=List[schemas.NewsItem])
def get_news():
    """
    【ニュース一覧取得】
    法改正や市政に関するニュース（のデモデータ）を返します。
    """
    # データベースは使わず、直接辞書データのリストを返しています。
    # FastAPがこれを自動的にJSONに変換し、schemas.NewsItemの定義に従ってバリデーションします。
    return [
        {
            "id": 1,
            "title": "市議会、電動キックボードに関する新条例を可決",
            "summary": "AIの安全性確保を目的とした新法案が国会に提出されました。開発者への義務付けが主な論点です。",
            "image_url": "https://placehold.co/600x400/2563eb/ffffff?text=AI+Law",
            "related_laws": ["道路交通法"]
        },
        {
            "id": 2,
            "title": "騒音規制区域の見直しについて",
            "summary": "物流クライシスへの対応として、ドローンによる市街地配送の規制が緩和される見通しです。",
            "image_url": "https://placehold.co/600x400/16a34a/ffffff?text=Drone",
            "related_laws": ["環境基本法", "騒音規制法"]
        }
    ]
