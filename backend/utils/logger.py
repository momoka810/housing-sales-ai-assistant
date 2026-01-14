"""
ログ管理モジュール
個人情報を含むデータをマスクしてログ出力します
"""

import logging
from typing import Dict, Any


# ログ設定
logging.basicConfig(
    level=logging.INFO,
    format='%(asctime)s - %(name)s - %(levelname)s - %(message)s'
)

logger = logging.getLogger(__name__)


# マスク対象のフィールド
SENSITIVE_FIELDS = [
    'annual_income',
    'savings',
    'loan_amount',
    'current_rent',
    'children_ages',
    'concerns',
    'competitor'
]


def mask_sensitive_data(data: Dict[str, Any]) -> Dict[str, Any]:
    """
    個人情報を含むフィールドをマスク
    
    Args:
        data: マスク対象のデータ
    
    Returns:
        マスクされたデータ
    """
    masked = data.copy()
    
    for field in SENSITIVE_FIELDS:
        if field in masked:
            if isinstance(masked[field], (int, float)):
                masked[field] = '***'
            elif isinstance(masked[field], list):
                masked[field] = ['***'] * len(masked[field])
            else:
                masked[field] = '***'
    
    # ネストされた辞書も処理
    if 'family' in masked and isinstance(masked['family'], dict):
        masked['family'] = mask_sensitive_data(masked['family'])
    
    return masked


def log_request(endpoint: str, data: Dict[str, Any]):
    """
    リクエストをログ出力（個人情報はマスク）
    
    Args:
        endpoint: エンドポイント名
        data: リクエストデータ
    """
    masked_data = mask_sensitive_data(data)
    logger.info(f"Request to {endpoint}: {masked_data}")


def log_error(endpoint: str, error: Exception):
    """
    エラーをログ出力
    
    Args:
        endpoint: エンドポイント名
        error: エラーオブジェクト
    """
    logger.error(f"Error in {endpoint}: {str(error)}", exc_info=True)

