"""
backend/app/api/v1/endpoints/system.py

【このファイルの役割】
システム全体に関わる汎用的なAPIや、まだカテゴリ分けされていない機能（チャットなど）を置いています。
ヘルスチェック（サーバーが生きているかの確認）や、モック用のユーザー情報取得などが含まれます。
"""

from fastapi import APIRouter
from app import schemas
import random

router = APIRouter(tags=["system"])

@router.get("/health")
def health_check():
    """
    【ヘルスチェック】
    サーバーが正常に稼働しているかを確認するためのエンドポイントです。
    AWSなどのクラウド環境で、ロードバランサーがサーバーの状態を監視する際によく使われます。
    """
    return {"status": "ok"}

@router.get("/")
def read_root():
    """
    【ルートエンドポイント】
    http://localhost:8000/ にアクセスした時に表示されるメッセージです。
    """
    return {"message": "Welcome to Hourei SNS API"}

@router.get("/user/me")
def get_user_me():
    """
    【ログインユーザー情報取得（モック）】
    本来は認証トークンを使って「現在のログインユーザー」を特定しますが、
    現在は開発用として固定のユーザー情報を返しています。
    """
    return {
        "id": "user_123",
        "name": "法務 太郎",
        "email": "taro.homu@example.com",
        "role": "expert"
    }

@router.post("/discussion/chat")
def chat_discussion(message: schemas.ChatMessage):
    """
    【AIチャット（モック）】
    ユーザーからのメッセージに対して、AIが返事をする機能をシミュレーションしています。
    現在はランダムな定型文を返していますが、将来的にはOpenAI APIなどをここに組み込みます。
    """
    # 返答のパターンを用意
    responses = [
        "その点については、第5条の解釈が分かれるところですね。",
        "過去の判例では、同様のケースで違法性が認められたことがあります。",
        "確かにその条文は現代の実態に即していない可能性があります。改正案を検討してみましょう。",
        "面白い視点です。関連するパブリックコメントも確認すると良いでしょう。"
    ]
    
    # リストの中からランダムに1つ選んで返す
    return {
        "role": "assistant",
        "content": random.choice(responses)
    }
