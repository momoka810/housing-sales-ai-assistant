"""
OpenAI API連携モジュール
比較文章と未来ストーリーを生成します
"""

from openai import OpenAI, APIError
from typing import Dict, Optional
from backend.config import Config


def get_openai_client():
    """
    OpenAIクライアントを取得
    proxiesパラメータエラーを回避するため、api_keyのみを明示的に指定
    """
    # APIキーを明示的に指定してクライアントを作成
    # proxiesパラメータは指定しない（環境変数から自動的に読み込まれないように）
    return OpenAI(api_key=Config.OPENAI_API_KEY)


def generate_comparison_text(
    competitor: Optional[str],
    loan_info: Dict,
    family_info: Dict
) -> str:
    """
    大手ハウスメーカーとの比較文章を生成
    
    Args:
        competitor: 競合ハウスメーカー名（任意）
        loan_info: ローン情報
        family_info: 家族情報
    
    Returns:
        比較文章
    """
    client = get_openai_client()
    
    # プロンプト作成
    # 競合ハウスメーカー名（入力があれば使用、なければ「大手ハウスメーカー」）
    competitor_name = competitor if competitor else "大手ハウスメーカー"
    
    prompt = f"""あなたは株式会社Gハウスの営業担当です。以下の情報を基に、「{competitor_name}」と「株式会社Gハウス」を比較する文章を作成してください。

【顧客情報】
- 家族構成: 大人{family_info.get('adults', 0)}人、子供{family_info.get('children', 0)}人
- 年収: {family_info.get('annual_income', 0):,}円
- 自己資金: {family_info.get('savings', 0):,}円

【ローン情報】
- 借入額: {loan_info.get('loan_amount', 0):,}円
- 月々の返済額: {loan_info.get('monthly_payment', 0):,}円

【株式会社Gハウスの強み】
以下の4つの強みを必ず反映させてください：
1. 高性能住宅：断熱性能、気密性能、耐震性能に優れた高品質な住宅
2. コストパフォーマンス：大手ハウスメーカーと比較して、同じ性能でも価格が抑えられる
3. 設計自由度：お客様の要望に合わせた自由な設計が可能
4. 地域密着：地域に根ざしたきめ細かいアフターサービスとサポート

【比較のポイント】
{competitor_name}と株式会社Gハウスを以下の観点で比較してください：
- 価格とコストパフォーマンス
- カスタマイズ性と設計自由度
- アフターサービスと地域密着度
- 建築品質と高性能仕様

営業が商談でそのまま読み上げられる、自然で説得力のある日本語で、200-300字程度で作成してください。
株式会社Gハウスの強み（高性能住宅・コストパフォーマンス・設計自由度・地域密着）を明確に伝え、{competitor_name}との違いを際立たせ、顧客の不安に寄り添う文章にしてください。
"""
    
    try:
        response = client.chat.completions.create(
            model=Config.OPENAI_MODEL,
            messages=[
                {"role": "system", "content": "あなたは株式会社Gハウスの営業のプロフェッショナルです。高性能住宅・コストパフォーマンス・設計自由度・地域密着を強みとする株式会社Gハウスの特徴を活かし、顧客に寄り添い、分かりやすく説明します。"},
                {"role": "user", "content": prompt}
            ],
            temperature=0.7,
            max_tokens=500
        )
        
        return response.choices[0].message.content.strip()
    
    except APIError as e:
        error_code = e.status_code if hasattr(e, 'status_code') else None
        error_message = str(e)
        
        # エラーコードに応じた分かりやすいメッセージ
        if error_code == 429:
            return "【エラー】OpenAI APIの使用量が上限に達しました。\n\n以下のいずれかを確認してください：\n1. OpenAIアカウントの支払い情報が設定されているか\n2. 使用量制限に達していないか\n3. プランが有効か\n\n詳細: https://platform.openai.com/account/billing"
        elif error_code == 404:
            return f"【エラー】指定されたモデル（{Config.OPENAI_MODEL}）にアクセスできません。\n\nモデル名を確認するか、config.txtファイルでOPENAI_MODELを変更してください。\n例: OPENAI_MODEL=gpt-3.5-turbo"
        elif error_code == 401:
            return "【エラー】OpenAI APIキーが無効です。\n\nconfig.txtファイルのOPENAI_API_KEYを確認してください。"
        else:
            return f"【エラー】比較文章の生成中にエラーが発生しました。\n\nエラーコード: {error_code}\n詳細: {error_message}"
    
    except Exception as e:
        return f"【エラー】比較文章の生成中に予期しないエラーが発生しました。\n\n詳細: {str(e)}"


def generate_future_story(
    loan_info: Dict,
    family_info: Dict,
    concerns: Optional[str]
) -> str:
    """
    その家族専用の未来ストーリーを生成
    
    Args:
        loan_info: ローン情報
        family_info: 家族情報
        concerns: 顧客の不安（任意）
    
    Returns:
        未来ストーリー
    """
    client = get_openai_client()
    
    # 子供の年齢情報
    children_info = ""
    if family_info.get('children', 0) > 0:
        ages = family_info.get('children_ages', [])
        if ages:
            children_info = f"（子供の年齢: {', '.join(map(str, ages))}歳）"
    
    # 家賃との差額を計算
    monthly_payment = loan_info.get('monthly_payment', 0)
    current_rent = loan_info.get('current_rent', 0)
    rent_difference = monthly_payment - current_rent
    rent_difference_abs = abs(rent_difference)
    
    # プロンプト作成
    prompt = f"""あなたは株式会社Gハウスの営業担当です。以下の家族がこの住宅を購入して暮らす未来のストーリーを、感情に寄り添いながら描写してください。

【家族構成】
- 大人{family_info.get('adults', 0)}人、子供{family_info.get('children', 0)}人{children_info}

【ローン情報】
- 月々の住宅ローン支払額: {monthly_payment:,}円
- 現在の家賃: {current_rent:,}円
- 家賃との差: {rent_difference:,}円

【顧客の不安】
{concerns if concerns else '特になし'}

【必須要素】
以下の要素を必ず含めてください：
1. 月々の住宅ローン支払額（{monthly_payment:,}円）を明記
2. 現在の家賃（{current_rent:,}円）を明記
3. 「今の家賃との差が月{rent_difference_abs:,}円でこの生活が手に入る」という気づきのシーン
4. 親が「この金額ならいける」と安心する心理描写

【描写するシーン】
以下のシーンを具体的に、臨場感を持って描写してください：
1. 朝の光が差し込むリビングでの家族の朝食（具体的な会話や様子）
2. 子供が自分の部屋で勉強や遊びに集中する様子（成長を感じられる描写）
3. 週末の家族時間やホームパーティーの様子（幸せな時間の描写）
4. 季節の移り変わりを感じられる生活（春夏秋冬の具体的なシーン）
5. 家賃との差額に気づき、安心する親の心理（「月◯円でこの生活が手に入る」という気づきと「この金額ならいける」という安心感を自然に描写）

【文体の指示】
営業資料として使える、感情に寄り添うが押し売りにならないトーンで作成してください。
- 押し付けがましくない、自然な語り口
- 顧客の気持ちに寄り添う表現
- 具体的なシーン描写で臨場感を持たせる（「〜している」「〜している様子」など）
- 親の安心感や「これならいける」という実感を、会話や思考として自然に描写
- 金額の気づきを「月◯円でこの生活が手に入る」という形で自然に表現

500-600字程度で、営業が商談でそのまま読み上げられる文章を作成してください。
段落分けを適切に行い、読みやすくしてください。
"""
    
    try:
        response = client.chat.completions.create(
            model=Config.OPENAI_MODEL,
            messages=[
                {"role": "system", "content": "あなたは株式会社Gハウスの営業のプロフェッショナルです。顧客の心に響く、温かみのある文章を作成します。押し売りにならず、感情に寄り添いながら、自然な語り口で営業資料として使える文章を書きます。"},
                {"role": "user", "content": prompt}
            ],
            temperature=0.8,
            max_tokens=800
        )
        
        return response.choices[0].message.content.strip()
    
    except APIError as e:
        error_code = e.status_code if hasattr(e, 'status_code') else None
        error_message = str(e)
        
        # エラーコードに応じた分かりやすいメッセージ
        if error_code == 429:
            return "【エラー】OpenAI APIの使用量が上限に達しました。\n\n以下のいずれかを確認してください：\n1. OpenAIアカウントの支払い情報が設定されているか\n2. 使用量制限に達していないか\n3. プランが有効か\n\n詳細: https://platform.openai.com/account/billing"
        elif error_code == 404:
            return f"【エラー】指定されたモデル（{Config.OPENAI_MODEL}）にアクセスできません。\n\nモデル名を確認するか、config.txtファイルでOPENAI_MODELを変更してください。\n例: OPENAI_MODEL=gpt-3.5-turbo"
        elif error_code == 401:
            return "【エラー】OpenAI APIキーが無効です。\n\nconfig.txtファイルのOPENAI_API_KEYを確認してください。"
        else:
            return f"【エラー】未来ストーリーの生成中にエラーが発生しました。\n\nエラーコード: {error_code}\n詳細: {error_message}"
    
    except Exception as e:
        return f"【エラー】未来ストーリーの生成中に予期しないエラーが発生しました。\n\n詳細: {str(e)}"


def generate_ai_content(
    loan_info: Dict,
    family_info: Dict,
    competitor: Optional[str] = None,
    concerns: Optional[str] = None
) -> Dict[str, str]:
    """
    AI生成コンテンツを統合生成
    
    Args:
        loan_info: ローン情報
        family_info: 家族情報
        competitor: 競合ハウスメーカー名（任意）
        concerns: 顧客の不安（任意）
    
    Returns:
        AI生成コンテンツの辞書
    """
    comparison = generate_comparison_text(competitor, loan_info, family_info)
    future_story = generate_future_story(loan_info, family_info, concerns)
    
    return {
        "comparison": comparison,
        "future_story": future_story
    }

