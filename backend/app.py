"""
住宅営業AIアシスタント - メインアプリケーション
FlaskでAPIサーバーを構築
"""

from flask import Flask, request, jsonify, send_from_directory
from flask_cors import CORS
import os
from backend.config import Config
from backend.loan_calculator import calculate_loan
from backend.ai_generator import generate_ai_content
from backend.utils.logger import log_request, log_error

# 設定の検証
try:
    Config.validate()
except ValueError as e:
    print(f"警告: {e}")

# Flaskアプリの作成
# 静的ファイルのパスを絶対パスで設定
base_dir = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
frontend_dir = os.path.join(base_dir, 'frontend')

app = Flask(__name__, static_folder=frontend_dir, static_url_path='')
app.config['SECRET_KEY'] = Config.SECRET_KEY

# CORS設定
CORS(app, origins=Config.CORS_ORIGINS)


@app.route('/')
def index():
    """フロントエンドのメインページを返す"""
    return send_from_directory(frontend_dir, 'index.html')


@app.route('/styles/<path:filename>')
def styles(filename):
    """CSSファイルを配信"""
    return send_from_directory(os.path.join(frontend_dir, 'styles'), filename)


@app.route('/scripts/<path:filename>')
def scripts(filename):
    """JavaScriptファイルを配信"""
    return send_from_directory(os.path.join(frontend_dir, 'scripts'), filename)


@app.route('/api/calculate-loan', methods=['POST'])
def api_calculate_loan():
    """
    ローン計算API
    POST /api/calculate-loan
    """
    try:
        data = request.get_json()
        
        # ログ出力（個人情報はマスク）
        log_request('/api/calculate-loan', data)
        
        # バリデーション
        required_fields = ['loan_amount', 'interest_rate', 'loan_period', 'current_rent']
        for field in required_fields:
            if field not in data:
                return jsonify({'error': f'{field}が不足しています'}), 400
        
        # ローン計算
        result = calculate_loan(
            loan_amount=int(data['loan_amount']),
            annual_interest_rate=float(data['interest_rate']),
            loan_period_years=int(data['loan_period']),
            current_rent=int(data['current_rent'])
        )
        
        return jsonify(result), 200
    
    except Exception as e:
        log_error('/api/calculate-loan', e)
        return jsonify({'error': str(e)}), 500


@app.route('/api/generate-content', methods=['POST'])
def api_generate_content():
    """
    AI生成コンテンツAPI
    POST /api/generate-content
    """
    try:
        data = request.get_json()
        
        # ログ出力（個人情報はマスク）
        log_request('/api/generate-content', data)
        
        # バリデーション
        if 'family_info' not in data or 'loan_info' not in data:
            return jsonify({'error': 'family_infoとloan_infoが必要です'}), 400
        
        family_info = data['family_info']
        loan_info = data['loan_info']
        competitor = data.get('competitor')
        concerns = data.get('concerns')
        
        # AI生成
        ai_content = generate_ai_content(
            loan_info=loan_info,
            family_info=family_info,
            competitor=competitor,
            concerns=concerns
        )
        
        return jsonify(ai_content), 200
    
    except Exception as e:
        log_error('/api/generate-content', e)
        return jsonify({'error': str(e)}), 500


@app.route('/api/generate-proposal', methods=['POST'])
def api_generate_proposal():
    """
    統合API - ローン計算とAI生成を一度に実行
    POST /api/generate-proposal
    """
    try:
        data = request.get_json()
        
        # ログ出力（個人情報はマスク）
        log_request('/api/generate-proposal', data)
        
        # バリデーション
        required_fields = [
            'annual_income', 'savings', 'loan_amount',
            'interest_rate', 'loan_period', 'current_rent', 'family'
        ]
        for field in required_fields:
            if field not in data:
                return jsonify({'error': f'{field}が不足しています'}), 400
        
        # ローン計算
        loan_result = calculate_loan(
            loan_amount=int(data['loan_amount']),
            annual_interest_rate=float(data['interest_rate']),
            loan_period_years=int(data['loan_period']),
            current_rent=int(data['current_rent'])
        )
        
        # 家族情報の準備
        family_info = {
            'adults': data['family'].get('adults', 0),
            'children': data['family'].get('children', 0),
            'children_ages': data['family'].get('children_ages', []),
            'annual_income': int(data['annual_income']),
            'savings': int(data['savings'])
        }
        
        # ローン情報の準備
        loan_info = {
            'loan_amount': int(data['loan_amount']),
            'monthly_payment': loan_result['monthly_payment'],
            'current_rent': int(data['current_rent']),
            'rent_difference': loan_result['rent_difference']
        }
        
        # AI生成
        competitor = data.get('competitor')
        concerns = data.get('concerns')
        
        ai_content = generate_ai_content(
            loan_info=loan_info,
            family_info=family_info,
            competitor=competitor,
            concerns=concerns
        )
        
        # 結果を統合
        result = {
            'loan_calculation': loan_result,
            'ai_content': ai_content
        }
        
        return jsonify(result), 200
    
    except Exception as e:
        log_error('/api/generate-proposal', e)
        return jsonify({'error': str(e)}), 500


@app.route('/health', methods=['GET'])
def health():
    """ヘルスチェックエンドポイント"""
    return jsonify({'status': 'ok'}), 200


if __name__ == '__main__':
    # 開発環境での起動
    app.run(
        host='0.0.0.0',
        port=Config.PORT,
        debug=Config.DEBUG
    )

