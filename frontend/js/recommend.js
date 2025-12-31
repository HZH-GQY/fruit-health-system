// 获取AI推荐
async function getRecommendations() {
    if (!currentPatient) {
        alert('请先选择病人');
        return;
    }
    
    const resultDiv = document.getElementById('recommendResult');
    resultDiv.innerHTML = '<div class="loading">正在生成推荐...</div>';
    
    try {
        const response = await fetch(`${API_BASE}/recommend`, {
            method: 'POST',
            headers: { 'Content-Type': 'application/json' },
            body: JSON.stringify({ patient_id: currentPatient.id })
        });
        
        const result = await response.json();
        
        if (result.success) {
            resultDiv.innerHTML = `
                <h3>为 ${result.patient_name} 推荐的水果</h3>
                <div class="success">
                    <pre>${result.recommendations}</pre>
                </div>
            `;
        } else {
            resultDiv.innerHTML = `<div class="error">推荐失败: ${result.error}</div>`;
        }
    } catch (error) {
        resultDiv.innerHTML = `<div class="error">请求失败: ${error.message}</div>`;
    }
}
