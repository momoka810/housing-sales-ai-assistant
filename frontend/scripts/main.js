// メインのJavaScriptファイル

// DOM要素の取得
const form = document.getElementById('proposal-form');
const inputSection = document.getElementById('input-section');
const outputSection = document.getElementById('output-section');
const generateBtn = document.getElementById('generate-btn');
const btnText = document.getElementById('btn-text');
const btnLoading = document.getElementById('btn-loading');
const backBtn = document.getElementById('back-btn');
const errorMessage = document.getElementById('error-message');
const childrenInput = document.getElementById('children');
const childrenAgesGroup = document.getElementById('children-ages-group');

// 子供の人数が変更されたときの処理
childrenInput.addEventListener('change', function() {
    const childrenCount = parseInt(this.value) || 0;
    if (childrenCount > 0) {
        childrenAgesGroup.style.display = 'block';
    } else {
        childrenAgesGroup.style.display = 'none';
    }
});

// フォーム送信処理
form.addEventListener('submit', async function(e) {
    e.preventDefault();
    
    // エラーメッセージを非表示
    errorMessage.style.display = 'none';
    
    // ボタンを無効化
    generateBtn.disabled = true;
    btnText.style.display = 'none';
    btnLoading.style.display = 'inline';
    
    try {
        // フォームデータを取得
        const formData = new FormData(form);
        
        // 子供の年齢を配列に変換
        const childrenAgesStr = formData.get('children_ages') || '';
        const childrenAges = childrenAgesStr
            ? childrenAgesStr.split(',').map(age => parseInt(age.trim())).filter(age => !isNaN(age))
            : [];
        
        // リクエストデータを構築
        const requestData = {
            annual_income: parseInt(formData.get('annual_income')),
            savings: parseInt(formData.get('savings')),
            loan_amount: parseInt(formData.get('loan_amount')),
            interest_rate: parseFloat(formData.get('interest_rate')),
            loan_period: parseInt(formData.get('loan_period')),
            current_rent: parseInt(formData.get('current_rent')),
            family: {
                adults: parseInt(formData.get('adults')),
                children: parseInt(formData.get('children')),
                children_ages: childrenAges
            }
        };
        
        // 任意項目を追加
        const competitor = formData.get('competitor');
        if (competitor) {
            requestData.competitor = competitor;
        }
        
        const concerns = formData.get('concerns');
        if (concerns) {
            requestData.concerns = concerns;
        }
        
        // API呼び出し
        const response = await fetch('/api/generate-proposal', {
            method: 'POST',
            headers: {
                'Content-Type': 'application/json'
            },
            body: JSON.stringify(requestData)
        });
        
        if (!response.ok) {
            const errorData = await response.json();
            throw new Error(errorData.error || 'エラーが発生しました');
        }
        
        const result = await response.json();
        
        // 結果を表示
        displayResults(result);
        
        // 入力セクションを非表示、出力セクションを表示
        inputSection.style.display = 'none';
        outputSection.style.display = 'block';
        
        // ページトップにスクロール
        window.scrollTo({ top: 0, behavior: 'smooth' });
        
    } catch (error) {
        console.error('Error:', error);
        showError(error.message || 'エラーが発生しました。もう一度お試しください。');
    } finally {
        // ボタンを再有効化
        generateBtn.disabled = false;
        btnText.style.display = 'inline';
        btnLoading.style.display = 'none';
    }
});

// 結果を表示する関数
function displayResults(result) {
    const loanCalc = result.loan_calculation;
    const aiContent = result.ai_content;
    
    // ローン計算結果を表示
    document.getElementById('monthly-payment').textContent = 
        formatCurrency(loanCalc.monthly_payment) + '円';
    
    document.getElementById('total-payment').textContent = 
        formatCurrency(loanCalc.total_payment) + '円';
    
    const rentDiff = loanCalc.rent_difference;
    const rentDiffElement = document.getElementById('rent-difference');
    rentDiffElement.textContent = formatCurrency(Math.abs(rentDiff)) + '円';
    rentDiffElement.style.color = rentDiff < 0 ? '#28a745' : '#dc3545';
    
    document.getElementById('rent-savings').textContent = 
        formatCurrency(loanCalc.rent_savings_per_year) + '円/年';
    
    // AI生成コンテンツを表示
    document.getElementById('comparison-content').textContent = 
        aiContent.comparison || '生成中...';
    
    document.getElementById('future-story-content').textContent = 
        aiContent.future_story || '生成中...';
}

// 数値をカンマ区切りでフォーマット
function formatCurrency(num) {
    return num.toLocaleString('ja-JP');
}

// エラーメッセージを表示
function showError(message) {
    errorMessage.textContent = message;
    errorMessage.style.display = 'block';
    
    // エラーメッセージまでスクロール
    errorMessage.scrollIntoView({ behavior: 'smooth', block: 'nearest' });
}

// 戻るボタンの処理
backBtn.addEventListener('click', function() {
    outputSection.style.display = 'none';
    inputSection.style.display = 'block';
    
    // フォームをリセット
    form.reset();
    
    // 子供の年齢入力欄を非表示
    childrenAgesGroup.style.display = 'none';
    
    // ページトップにスクロール
    window.scrollTo({ top: 0, behavior: 'smooth' });
});

