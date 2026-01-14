"""
住宅ローン計算モジュール
元利均等返済方式で月々の返済額を計算します
"""

import math
from typing import Dict


def calculate_monthly_payment(
    loan_amount: int,
    annual_interest_rate: float,
    loan_period_years: int
) -> Dict[str, float]:
    """
    元利均等返済方式で月々の返済額を計算
    
    Args:
        loan_amount: 借入額（円）
        annual_interest_rate: 年利（%）
        loan_period_years: 返済年数
    
    Returns:
        計算結果の辞書
    """
    # 月利に変換
    monthly_interest_rate = annual_interest_rate / 100 / 12
    
    # 返済回数（月数）
    total_months = loan_period_years * 12
    
    # 元利均等返済の計算式
    if monthly_interest_rate == 0:
        # 金利0%の場合
        monthly_payment = loan_amount / total_months
    else:
        # 通常の計算
        monthly_payment = loan_amount * (
            monthly_interest_rate * (1 + monthly_interest_rate) ** total_months
        ) / (
            (1 + monthly_interest_rate) ** total_months - 1
        )
    
    # 総返済額
    total_payment = monthly_payment * total_months
    
    return {
        "monthly_payment": round(monthly_payment),
        "total_payment": round(total_payment),
        "total_interest": round(total_payment - loan_amount)
    }


def compare_with_rent(
    monthly_payment: float,
    current_rent: int
) -> Dict[str, float]:
    """
    月々の返済額と現在の家賃を比較
    
    Args:
        monthly_payment: 月々の返済額
        current_rent: 現在の家賃
    
    Returns:
        比較結果の辞書
    """
    difference = monthly_payment - current_rent
    savings_per_year = (current_rent - monthly_payment) * 12 if difference < 0 else 0
    
    return {
        "rent_difference": round(difference),
        "rent_savings_per_year": round(savings_per_year),
        "is_cheaper_than_rent": difference < 0
    }


def calculate_loan(
    loan_amount: int,
    annual_interest_rate: float,
    loan_period_years: int,
    current_rent: int
) -> Dict:
    """
    ローン計算と家賃比較を統合
    
    Args:
        loan_amount: 借入額（円）
        annual_interest_rate: 年利（%）
        loan_period_years: 返済年数
        current_rent: 現在の家賃（円）
    
    Returns:
        計算結果の辞書
    """
    # ローン計算
    loan_result = calculate_monthly_payment(
        loan_amount, annual_interest_rate, loan_period_years
    )
    
    # 家賃比較
    rent_comparison = compare_with_rent(
        loan_result["monthly_payment"], current_rent
    )
    
    return {
        **loan_result,
        **rent_comparison
    }

