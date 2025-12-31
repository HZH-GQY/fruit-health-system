// 检测水果（通用函数）
async function detectFruit(imageBlob) {
    if (!currentPatient) {
        alert('请先选择病人');
        return;
    }
    
    const resultDiv = document.getElementById('detectResult');
    resultDiv.innerHTML = '<div class="loading">正在识别...</div>';
    
    try {
        const formData = new FormData();
        formData.append('image', imageBlob);
        
        const response = await fetch(`${API_BASE}/detect`, {
            method: 'POST',
            body: formData
        });
        
        const result = await response.json();
        
        if (result.success && result.detections.length > 0) {
            const detection = result.detections[0];
            resultDiv.innerHTML = `
                <div class="success">
                    <h3>识别结果</h3>
                    <p><strong>水果:</strong> ${detection.fruit}</p>
                    <p><strong>置信度:</strong> ${(detection.confidence * 100).toFixed(2)}%</p>
                </div>
            `;
            
            // 自动检查安全性
            await autoCheckSafety(detection.fruit);
        } else {
            resultDiv.innerHTML = '<div class="error">未检测到水果</div>';
        }
    } catch (error) {
        resultDiv.innerHTML = `<div class="error">识别失败: ${error.message}</div>`;
    }
}

// 自动检查安全性
async function autoCheckSafety(fruitName) {
    try {
        const response = await fetch(`${API_BASE}/check-safety`, {
            method: 'POST',
            headers: { 'Content-Type': 'application/json' },
            body: JSON.stringify({
                patient_id: currentPatient.id,
                fruit_name: fruitName
            })
        });
        
        const result = await response.json();
        
        // 如果不安全，立即显示警告
        if (!result.safe) {
            showAlert(result);
        }
    } catch (error) {
        console.error('安全检查失败:', error);
    }
}
