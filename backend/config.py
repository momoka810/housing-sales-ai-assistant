"""
設定管理モジュール
環境変数を優先し、なければconfig.txtファイルから設定を読み込みます
（デプロイ環境では環境変数、ローカル環境ではconfig.txtファイルを使用）
"""

import os


def load_config_from_file():
    """
    config.txtファイルから設定を読み込む
    """
    config = {}
    config_path = os.path.join(os.path.dirname(os.path.dirname(__file__)), 'config.txt')
    
    if os.path.exists(config_path):
        with open(config_path, 'r', encoding='utf-8') as f:
            for line in f:
                line = line.strip()
                # コメント行や空行をスキップ
                if not line or line.startswith('#'):
                    continue
                # キー=値の形式を解析
                if '=' in line:
                    key, value = line.split('=', 1)
                    key = key.strip()
                    value = value.strip()
                    # コメントを除去
                    if '#' in value:
                        value = value.split('#')[0].strip()
                    config[key] = value
    
    return config


def get_config_value(key, default=""):
    """
    環境変数を優先し、なければconfig.txtファイルから値を取得
    """
    # 環境変数を優先
    env_value = os.environ.get(key)
    if env_value:
        return env_value
    
    # config.txtファイルから読み込み
    _config = load_config_from_file()
    return _config.get(key, default)


class Config:
    """アプリケーション設定"""
    
    # OpenAI API設定（環境変数を優先）
    OPENAI_API_KEY = get_config_value("OPENAI_API_KEY", "")
    OPENAI_MODEL = get_config_value("OPENAI_MODEL", "gpt-3.5-turbo")  # gpt-4にアクセスできない場合はgpt-3.5-turboを使用
    
    # Flask設定（環境変数を優先）
    SECRET_KEY = get_config_value("SECRET_KEY", "dev-secret-key-change-in-production")
    _debug_value = get_config_value("FLASK_DEBUG", "False")
    DEBUG = str(_debug_value).lower() == "true"
    PORT = int(os.environ.get("PORT", get_config_value("PORT", 5050)))  # RenderではPORT環境変数が自動設定される
    
    # CORS設定
    CORS_ORIGINS = ["*"]  # 本番環境では適切なオリジンを設定
    
    @staticmethod
    def validate():
        """設定の妥当性をチェック"""
        if not Config.OPENAI_API_KEY or Config.OPENAI_API_KEY == "your_openai_api_key_here":
            error_msg = "OPENAI_API_KEYが設定されていません。"
            if os.environ.get("OPENAI_API_KEY"):
                error_msg += "環境変数OPENAI_API_KEYを確認してください。"
            else:
                error_msg += "config.txtファイルまたは環境変数OPENAI_API_KEYを確認してください。"
            raise ValueError(error_msg)

