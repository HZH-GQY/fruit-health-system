// 检查水果安全性
async function checkSafety() {
    if (!currentPatient) {
        alert('请先选择病人');
        return;
    }
    
    const fruitName = document.getElementById('fruitInput').value.trim();
    if (!fruitName) {
        alert('请输入水果名称');
        return;
    }
    
    const resultDiv = document.getElementById('checkResult');
    resultDiv.innerHTML = '<div class="loading">正在检查...</div>';
    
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
        displaySafetyResult(result);
        
        // 如果不安全，显示警告弹窗
        if (!result.safe) {
            showAlert(result);
        }
    } catch (error) {
        resultDiv.innerHTML = `<div class="error">检查失败: ${error.message}</div>`;
    }
}

// 显示安全检查结果
function displaySafetyResult(result) {
    const resultDiv = document.getElementById('checkResult');
    
    if (result.safe) {
        resultDiv.innerHTML = `
            <div class="success">
                <h3>${result.message}</h3>
                <p>${result.patient_name}可以安全食用${result.fruit}</p>
            </div>
        `;
    } else {
        resultDiv.innerHTML = `
            <div class="error">
                <h3>${result.message}</h3>
                <p><strong>原因:</strong></p>
                <ul>
                    ${result.reasons.map(r => `<li>${r}</li>`).join('')}
                </ul>
            </div>
        `;
    }
}

// 显示警告弹窗
function showAlert(result) {
    const modal = document.getElementById('alertModal');
    const message = document.getElementById('alertMessage');
    
    message.innerHTML = `
        <h3>${result.message}</h3>
        <p><strong>病人:</strong> ${result.patient_name}</p>
        <p><strong>水果:</strong> ${result.fruit}</p>
        <p><strong>危险原因:</strong></p>
        <ul>
            ${result.reasons.map(r => `<li>${r}</li>`).join('')}
        </ul>
        <p style="margin-top: 20px; font-weight: bold; color: #dc3545;">
            请立即停止食用！
        </p>
    `;
    
    modal.style.display = 'block';
    
    // 播放警告音（如果浏览器支持）
    playAlertSound();
}

// 关闭弹窗
function closeModal() {
    document.getElementById('alertModal').style.display = 'none';
}

// 播放警告音
function playAlertSound() {
    const audio = new Audio('data:audio/wav;base64,UklGRnoGAABXQVZFZm10IBAAAAABAAEAQB8AAEAfAAABAAgAZGF0YQoGAACBhYqFbF1fdJivrJBhNjVgodDbq2EcBj+a2/LDciUFLIHO8tiJNwgZaLvt559NEAxQp+PwtmMcBjiR1/LMeSwFJHfH8N2QQAoUXrTp66hVFApGn+DyvmwhBSuBzvLZiTYIGGS57OihUBELTKXh8bllHAU2jdXvzn0vBSh+zPDajzsKElyx6OyrWBUIQ5zd8sFuJAUuhM/z24k2CBhku+zooVARC0yl4fG5ZRwFNo3V7859LwUofsz');
    audio.play().catch(() => {});
}
