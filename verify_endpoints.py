"""
backend/verify_endpoints.py

【このスクリプトの役割】
バックエンドAPIのエンドポイントが正常に動作しているかを確認するための、簡易的なテストスクリプトです。
開発中にサーバーの状態をチェックするために使います。

【使い方】
ターミナルで実行します:
$ python3 verify_endpoints.py
"""

import requests
import json
import sys

# テスト対象のベースURL（ローカルサーバー）
BASE_URL = "http://localhost:8000"

def check(url):
    """URLにアクセスして、ステータスコードとJSONデータを返します"""
    print(f"Checking {url}...", end=" ")
    try:
        r = requests.get(url)
        if r.status_code == 200:
            print("OK")
            return r.json()
        else:
            print(f"FAIL ({r.status_code})")
            print(r.text)
            return None
    except Exception as e:
        print(f"ERROR: {e}")
        return None

def main():
    """メイン処理"""
    
    # 1. ルートパスのチェック (Health checkに近い)
    check(f"{BASE_URL}/")
    
    # 2. 法令検索APIのチェック
    # api/v1 リファクタリング後であれば /laws/search や /api/laws/search などを確認すべきですが、
    # 以前の互換性パス /api/laws があればそれもチェックします。
    # ここでは例として /laws/search をチェックします。
    laws_data = check(f"{BASE_URL}/laws/search?keyword=Constitution")
    if laws_data and "items" in laws_data:
        print(f"  -> Found {len(laws_data['items'])} laws")
    else:
        print("  -> 'items' key missing or empty")

    # 3. タイムラインAPIのチェック
    timeline_data = check(f"{BASE_URL}/api/timeline")
    if timeline_data and "discussions" in timeline_data:
         print(f"  -> Found {len(timeline_data['discussions'])} discussions")
         if len(timeline_data['discussions']) > 0:
             print(f"  -> Sample: {timeline_data['discussions'][0]}")
    else:
        print("  -> 'discussions' key missing or empty")

if __name__ == "__main__":
    main()
