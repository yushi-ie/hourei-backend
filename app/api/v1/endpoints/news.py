"""
backend/app/api/v1/endpoints/news.py

【このファイルの役割】
「ニュース」機能に関連するAPIを定義しています。
NewsAPIを使用して最新の法改正・政治関連のニュースを取得し、
関連する議論（Discussion）と紐付けて返します。

【提供するエンドポイント】
- GET /api/news: ニュース一覧の取得
- POST /api/news/analyze: ニュース分析（オンデマンド）
"""

import os
import requests
from fastapi import APIRouter, Depends
from typing import List, Union
from sqlalchemy.orm import Session

from app import schemas, models
from app.db.session import get_db

# /api/news というURLプレフィックスでルーターを作成
router = APIRouter(prefix="/api/news", tags=["news"])
# /news というURLでもアクセスできるようにエイリアス（別名）を作成
router_alias = APIRouter(prefix="/news", tags=["news_alias"])

@router.get("", response_model=List[schemas.NewsItem])
@router_alias.get("", response_model=List[schemas.NewsItem])
def get_news(db: Session = Depends(get_db)):
    """
    【ニュース一覧取得】
    NewsAPIを使用して最新のニュースを取得し、関連する議論を紐付けて返します。
    APIキーが設定されていない場合や取得に失敗した場合は、モックデータを返します。
    """
    api_key = os.getenv("NEWS_API_KEY")
    news_items_data = []

    # --- NewsAPIからの取得 ---
    if api_key:
        print(f"DEBUG: API Key found: {api_key[:4]}***")
        try:
            # 日本の法律、条例、行政、規制に関連するニュースを取得
            query_url = "https://newsapi.org/v2/everything"
            params = {
                "q": "法律 OR 条例 OR 行政 OR 規制 OR 裁判",
                "language": "jp",
                "sortBy": "publishedAt",
                "apiKey": api_key,
                "pageSize": 10
            }
            print(f"DEBUG: Requesting NewsAPI: {query_url} with params {params}")
            resp = requests.get(query_url, params=params, timeout=5)
            print(f"DEBUG: Response Status: {resp.status_code}")
            if resp.status_code == 200:
                data = resp.json()
                print(f"DEBUG: Response JSON Keys: {data.keys()}")
                articles = data.get("articles", [])
                print(f"DEBUG: Articles count: {len(articles)}")
                for idx, art in enumerate(articles):
                    news_items_data.append({
                        "id": art.get("url", str(idx)), # URLをID代わりにするか、インデックスを使用
                        "title": art.get("title", "No Title"),
                        "summary": art.get("description") or "概要なし",
                        "image_url": art.get("urlToImage"),
                        "related_laws": [] # APIからは法令名は直接取れないため空リスト
                    })
            else:
                # エラーログなどを出すべきだが、今回はprintのみ
                print(f"NewsAPI Error: {resp.status_code} - {resp.text}")
        except Exception as e:
            print(f"NewsAPI Exception: {e}")
    else:
        print("DEBUG: No API Key found.")

    # --- フォールバック（モックデータ） ---
    # APIキーがない、または取得できたニュースが0件の場合はモックを表示
    if not news_items_data:
        news_items_data = [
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

    # --- 議論（Discussion）との紐付け ---
    
    # 既存の議論を検索するために、最新の議論をいくつか取得しておく
    recent_discussions = db.query(models.Discussion).order_by(models.Discussion.created_at.desc()).limit(30).all()
    
    result_items = []
    
    for item in news_items_data:
        related = []
        news_title = item["title"]
        news_laws = item.get("related_laws", [])

        # 簡易的な関連付けロジック
        for d in recent_discussions:
            is_related = False
            
            # ロジック1: 議論のタイトルがニュースタイトルに含まれる（またはその逆）
            if d.title and (d.title in news_title or news_title in d.title):
                is_related = True
            
            # ロジック2: ニュースの関連法令と議論の対象法令が一致
            if not is_related and news_laws and d.law_title:
                 # 部分一致も許容する（"道路交通法" と "道路交通法改正案" など）
                 for law in news_laws:
                     if law in d.law_title or d.law_title in law:
                         is_related = True
                         break
            
            if is_related:
                # 重複チェック（念のため）
                if not any(r.id == d.id for r in related):
                    # Pydanticモデル（DiscussionOut）に変換して追加
                    related.append(schemas.DiscussionOut.from_orm(d))

        # IDの型変換（必要であれば）
        # schemas.NewsItemのidは Union[int, str] に変更済み
        
        # Pydanticモデルを作成
        news_obj = schemas.NewsItem(
            id=item["id"],
            title=item["title"],
            summary=item["summary"] or "",
            image_url=item["image_url"],
            related_laws=news_laws,
            related_discussions=related
        )
        result_items.append(news_obj)

    return result_items


@router.post("/analyze", response_model=List[str])
def analyze_laws(request: schemas.NewsAnalysisRequest):
    """
    【ニュース関連法令解析】
    指定されたニュースのタイトルと概要を元に、OpenAIを使用して関連する法令名を抽出します。
    """
    openai_key = os.getenv("OPENAI_API_KEY")
    if not openai_key:
        return []

    try:
        from openai import OpenAI
        client = OpenAI(api_key=openai_key)
        
        system_prompt = """
あなたは日本の法律の専門家です。
与えられたニュースのタイトルと概要から、その記事に関連する可能性が高い日本の「法令名」（法律、政令、条令など）を抽出してください。
出力はJSONフォーマットで、"laws" というキーに法令名のリスト（文字列配列）を含めてください。
関連する法令が特定できない場合は、空リストにしてください。

Example Response:
{ "laws": ["道路交通法", "刑法"] }
"""
        
        user_message = f"Title: {request.title}\nSummary: {request.summary}"

        completion = client.chat.completions.create(
            model="gpt-4o-mini",
            messages=[
                {"role": "system", "content": system_prompt},
                {"role": "user", "content": user_message}
            ],
            response_format={ "type": "json_object" }
        )
        
        response_content = completion.choices[0].message.content
        if response_content:
            import json
            data = json.loads(response_content)
            return data.get("laws", [])
            
    except Exception as e:
        print(f"Analysis Error: {e}")
        return []
    
    return []
