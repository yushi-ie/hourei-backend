"""
backend/app/services/laws_api_client.py

【このファイルの役割】
外部のシステムである「e-Gov 法令API」と通信するためのプログラムです。
私たちのアプリと、国のデータベース（e-Gov）の間の「通訳」のような役割をします。

主な機能:
1. e-Gov APIへのリクエスト送信（HTTP通信）
2. 返ってきた複雑なXML/JSONデータの整形
3. データの整理（目次構造の作成など）
"""

import json
import urllib.parse
import httpx # 非同期通信のためのライブラリ
import re
from typing import Optional, Dict, Any, List

class LawsAPIClient:
    """
    法令API v2 クライアント（非同期対応版）
    """
    
    BASE_URL = "https://laws.e-gov.go.jp/api/2"
    
    @staticmethod
    async def _make_request(url: str) -> Dict[str, Any]:
        """
        【内部用】指定されたURLに実際にアクセスしてデータを取ってくる関数
        """
        try:
            headers = {
                'User-Agent': 'LawsAIMCP/1.0', # アプリ名を名乗る
                'Accept': 'application/json'
            }
            # 非同期クライアントを作成してリクエスト送信
            async with httpx.AsyncClient(timeout=30.0) as client:
                response = await client.get(url, headers=headers)
                
                # 404エラー（見つからない）の場合のハンドリング
                if response.status_code == 404:
                    try:
                        error_data = response.json()
                    except:
                        error_data = {}
                    # e-Gov特有のエラーコード判定
                    if error_data.get("code") == "404001":
                        return {"results": [], "total_count": 0, "error": "no_results"}
                    return {"error": f"http_error_{response.status_code}", "message": error_data.get("message", "")}

                # HTTPエラーがあれば例外を発生
                response.raise_for_status()
                return response.json()
                 
        except httpx.HTTPStatusError as e:
            return {"error": f"http_error_{e.response.status_code}", "message": str(e)}
        except Exception as e:
            return {"error": "request_failed", "message": str(e)}
    
    @staticmethod
    async def call_api(endpoint: str, params: Dict[str, Any], path_param: Optional[str] = None) -> Dict[str, Any]:
        """
        APIを呼び出すためのメインの関数。
        パラメータをURLの形式（クエリ文字列）に変換してリクエストを送ります。
        """
        # パラメータの整理 (Noneの除外やリストの結合など)
        clean_params = {}
        for k, v in params.items():
            if v is not None:
                if isinstance(v, list):
                    clean_params[k] = ','.join(str(item) for item in v)
                else:
                    clean_params[k] = str(v)
        
        query_string = urllib.parse.urlencode(clean_params, encoding='utf-8')
        
        # URLの組み立て
        if path_param:
            url = f"{LawsAPIClient.BASE_URL}/{endpoint}/{urllib.parse.quote(path_param, safe='')}"
        else:
            url = f"{LawsAPIClient.BASE_URL}/{endpoint}"
        
        if query_string:
            url += f"?{query_string}"
        
        # リクエスト実行
        return await LawsAPIClient._make_request(url)

class ResponseFormatter:
    """
    e-Gov APIから返ってきた複雑なデータを、アプリで使いやすい形に整形するクラス
    """
    
    @staticmethod
    def format_search_results(results: Dict[str, Any], search_type: str) -> Dict[str, Any]:
        """
        検索結果のリストを整理して返します。
        APIのエラー判定などもここで行います。
        """
        formatted = {
            "search_type": search_type,
            "total_count": 0,
            "returned_count": 0,
            "has_error": False,
            "error_message": "",
            "items": [],
            "search_hints": {}
        }
        
        if "error" in results:
            formatted["has_error"] = True
            formatted["error_message"] = results.get("message", results.get("error", ""))
            return formatted
        
        # --- キーワード検索の結果処理 ---
        if search_type == "keyword":
            formatted["total_count"] = results.get("total_count", 0)
            formatted["returned_count"] = results.get("sentence_count", 0)
            
            items = results.get("items", [])
            for item in items:
                law_info = item.get("law_info", {})
                revision_info = item.get("revision_info", {})
                sentences = item.get("sentences", [])
                
                # 検索にヒットした条文ごとにデータを整理
                for sentence in sentences:
                    formatted["items"].append({
                        "law_id": law_info.get("law_id"),
                        "law_title": revision_info.get("law_title"),
                        "law_num": law_info.get("law_num"),
                        "law_type": law_info.get("law_type"),
                        "category": revision_info.get("category"),
                        "promulgation_date": law_info.get("promulgation_date"),
                        "position": sentence.get("position"),
                        # HTMLタグ（<Re>など）を除去してテキストのみにする
                        "text": re.sub(r'<[^>]+>', '', sentence.get("text", "")),
                        "raw_text": sentence.get("text", "")
                    })
            
            # まだ読み込んでいない結果があるか？（「もっと見る」用）
            if formatted["total_count"] > formatted["returned_count"]:
                formatted["search_hints"]["has_more"] = True
                formatted["search_hints"]["next_offset"] = results.get("next_offset", 0)
            
        # --- 法令詳細データの結果処理 ---
        elif search_type == "law_data":
            # ここでは基本的なメタデータ（タイトルなど）だけ抽出します
            # 詳細な条文構造は extract_articles_with_structure で処理します
            law_info = results.get("law_info", {})
            revision_info = results.get("revision_info", {})
            
            formatted["total_count"] = 1
            formatted["returned_count"] = 1
            formatted["items"] = [{
                "law_id": law_info.get("law_id"),
                "law_title": revision_info.get("law_title"),
                "law_num": law_info.get("law_num"),
                "law_type": law_info.get("law_type"),
                "category": revision_info.get("category"),
                "promulgation_date": law_info.get("promulgation_date"),
                "last_amendment_date": revision_info.get("amendment_promulgate_date"),
                "law_full_text": results.get("law_full_text", {}),
                "has_attachments": bool(results.get("attached_files_info"))
            }]
        
        return formatted
    
    @staticmethod
    def extract_articles_with_structure(law_data: Dict[str, Any]) -> Dict[str, Any]:
        """
        法令の全データから「目次構造（編・章・節）」と「条文」を抽出します。
        e-Govのデータは木構造（入れ子）になっているため、再帰的に読み解きます。
        """
        articles = []
        structure = []
        
        # 現在どの章や節にいるかを記録しておくための変数
        current_context = {
            "Part": None,      # 編
            "Chapter": None,   # 章
            "Section": None,   # 節
            "Subsection": None # 款
        }

        def parse_element(element: Any) -> None:
            """XML構造を再帰的に巡回する内部関数"""
            if not isinstance(element, dict):
                return
            
            tag = element.get("tag", "")
            attr = element.get("attr", {})
            
            # --- 目次要素（章など）が見つかった場合 ---
            if tag in ["Part", "Chapter", "Section", "Subsection"]:
                # タイトルを取得（childrenの中から探す）
                title_elem = next((c for c in element.get("children", []) if isinstance(c, dict) and c.get("tag") == f"{tag}Title"), None)
                title_text = ResponseFormatter._extract_text(title_elem) if title_elem else ""
                
                struct_item = {
                    "type": tag,
                    "num": attr.get("Num", ""),
                    "title": title_text,
                    "id": f"{tag}_{attr.get('Num', '')}_{len(structure)}" # 一意なIDを生成
                }
                structure.append(struct_item)
                current_context[tag] = struct_item
                
                # 下位階層に入ったので、それより下のコンテキストをクリアする場合はここで制御
                tags = ["Part", "Chapter", "Section", "Subsection"]
                reset = False
                for t in tags:
                    if reset: current_context[t] = None
                    if t == tag: reset = True

            # --- 条文（Article）が見つかった場合 ---
            elif tag == "Article":
                article_num = attr.get("Num", "")
                article_text = ResponseFormatter._extract_text(element)
                
                if article_num and article_text:
                    articles.append({
                        "article_num": article_num,
                        "article_text": article_text,
                        # この条文がどの章・節に属しているかの情報を付与
                        "context": {k: v["title"] if v else None for k, v in current_context.items()},
                        # フロントエンドで重複エラーが出ないよう、indexを使って一意なIDにする
                        "id": f"Article_{article_num}_{len(articles)}"
                    })
            
            # 子要素があればさらに深く探索（再帰呼び出し）
            children = element.get("children", [])
            if isinstance(children, list):
                for child in children:
                    parse_element(child)
        
        law_full_text = law_data.get("law_full_text", {})
        parse_element(law_full_text)
        
        return {
            "articles": articles,
            "structure": structure
        }
    
    @staticmethod
    def _extract_text(element: Any) -> str:
        """ネストされたタグの中から純粋なテキストを取り出すヘルパー関数"""
        if isinstance(element, str):
            return element
        elif isinstance(element, dict):
            text_parts = []
            children = element.get("children", [])
            if isinstance(children, list):
                for child in children:
                    text_parts.append(ResponseFormatter._extract_text(child))
            return "".join(text_parts)
        return ""
