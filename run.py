"""
アプリケーション起動スクリプト
プロジェクトルートから実行: python run.py
"""

import sys
import os

# プロジェクトルートをパスに追加
project_root = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, project_root)

from backend.app import app
from backend.config import Config

if __name__ == '__main__':
    print("=" * 50)
    print("🏠 住宅営業AIアシスタント")
    print("=" * 50)
    print(f"サーバーを起動しています...")
    print(f"URL: http://localhost:{Config.PORT}")
    print("=" * 50)
    
    app.run(
        host='0.0.0.0',
        port=Config.PORT,
        debug=Config.DEBUG
    )

