"""
backend/app/api/v1/endpoints/laws.py

【このファイルの役割】
「法令」に関連するAPI（検索、ツリー表示、詳細取得）を定義しています。
外部の e-Gov 法令API (v2) を呼び出してデータを取得し、フロントエンドが使いやすい形に整形して返します。

【提供するエンドポイント】
- GET /laws/search: キーワード検索
- GET /laws/tree: カテゴリツリーまたはカテゴリ内の法令一覧
- GET /api/laws/{id}: 法令の詳細（条文データ）
"""

from fastapi import APIRouter, Depends, HTTPException, Query
from typing import List, Optional
from sqlalchemy.orm import Session

from app import schemas
# e-Gov APIとの通信を担当するサービスクラスをインポート
from app.services.laws_api_client import LawsAPIClient, ResponseFormatter
from app.db.session import get_db

# ルーターの定義
# prefix="/laws" なので、このファイルの機能は基本的に /laws/... というURLになります
router = APIRouter(prefix="/laws", tags=["laws"])
# こちらは /api/laws/... というURL用です（互換性や設計の都合で分けることがあります）
router_api = APIRouter(prefix="/api/laws", tags=["laws_api"])

@router.get("/search")
async def search_laws(keyword: str = Query(..., min_length=1), offset: int = 0):
    """
    【法令検索】
    キーワードを指定して e-Gov API を検索します。
    - keyword: 検索したい言葉（必須）
    - offset: 検索結果の何件目から取得するか（ページネーション用）
    
    戻り値: 検索結果のリスト（法令名、法令番号、スニペットなど）
    """
    # API呼び出し用のパラメータ準備
    params = {
        "keyword": keyword,
        "limit": 10,  # 一度に取得する件数
        "offset": offset,
        "sentence_text_size": 300 # 条文の抜粋文字数
    }
    
    # LawsAPIClientを使って非同期で外部APIを叩きます
    results = await LawsAPIClient.call_api("keyword", params)
    
    # 取得した生データを、使いやすい形に整形して返します
    return ResponseFormatter.format_search_results(results, "keyword")

@router.get("/tree", response_model=List[schemas.LawTreeItem])
async def get_law_tree(category: Optional[str] = None):
    """
    【法令ツリー／カテゴリ取得】
    左サイドバーのツリー表示に使われます。
    - category未指定時: 「憲法」「民事」などの大カテゴリ一覧を返します。
    - category指定時: そのカテゴリに含まれる法令の一覧を検索して返します。
    """
    # 表示したいカテゴリのリスト（ハードコード）
    categories_list = [
        "憲法", "行政組織", "地方自治", "司法", 
        "民事", "刑事", "警察", "消防", "国土開発", "土地・建物",
        "道路", "河川", "運輸", "通信", "労働", "社会福祉",
        "衛生・公衆安全", "環境保全", "教育・文化", "産業通商",
        "農林水産", "財政・金融", "外務", "防衛"
    ]

    # カテゴリが指定されている場合（例: category="民事"）
    # そのカテゴリに属する法令を探して返します
    if category:
        if category not in categories_list:
            return [] # 知らないカテゴリなら空リスト
            
        params = {
            "keyword": category, # カテゴリ名をキーワードにして検索（簡易的な実装）
            "limit": 50,
            "category": 1 
        }
        
        try:
            results = await LawsAPIClient.call_api("keyword", params) 
            formatted = ResponseFormatter.format_search_results(results, "keyword")
            
            # 結果から法令とIDのペアを抜き出し、重複を除いてリスト化します
            laws = []
            seen_laws = set()
            for item in formatted["items"]:
                if item["law_id"] not in seen_laws:
                    laws.append(schemas.LawTreeItem(
                        id=item["law_id"],
                        name=item["law_title"],
                        type="law" # フロントエンドでアイコンを変えるための種類識別子
                    ))
                    seen_laws.add(item["law_id"])
            return laws
            
        except Exception as e:
            print(f"Error fetching category {category}: {e}")
            return []

    # カテゴリが指定されていない場合
    # カテゴリ名のリストを返します（ツリーの第一階層）
    return [
        schemas.LawTreeItem(id=f"cat_{cat}", name=cat, type="category", children=[]) 
        for cat in categories_list
    ]

@router_api.get("/{law_id}")
async def get_law_detail(law_id: str):
    """
    【法令詳細取得】
    法令IDを指定して、その法令の全ての条文と目次構造を取得します。
    - law_id: 取得したい法令のID
    """
    params = {
        "law_full_text_format": "json" # 全文をJSON形式で要求
    }
    # 詳細データ取得APIを呼び出し
    results = await LawsAPIClient.call_api("law_data", params, law_id)
    
    if "error" in results:
        raise HTTPException(status_code=404, detail="Law not found")
        
    formatted_data = ResponseFormatter.format_search_results(results, "law_data")
    if not formatted_data["items"]:
         raise HTTPException(status_code=404, detail="Law content empty")
    
    law_meta = formatted_data["items"][0]
    # 条文テキストと、目次（編・章・節）の構造データを抽出します
    struct_data = ResponseFormatter.extract_articles_with_structure(results)
    
    return {
        "law_id": law_meta.get("law_id"),
        "law_title": law_meta.get("law_title"),
        "law_num": law_meta.get("law_num"),
        "law_type": law_meta.get("law_type"),
        "category": law_meta.get("category"),
        "promulgation_date": law_meta.get("promulgation_date"),
        "last_amendment_date": law_meta.get("last_amendment_date"),
        "articles": struct_data["articles"],   # 条文本体
        "structure": struct_data["structure"]  # 目次データ
    }

# エイリアス（別名）エンドポイント
# /laws/detail/{id} でも同じ処理が呼ばれるようにしておきます
@router.get("/detail/{law_id}")
async def get_law_detail_alias(law_id: str):
    return await get_law_detail(law_id)
