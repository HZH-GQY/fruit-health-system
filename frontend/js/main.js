// ==================== 全局变量 ====================
let currentPatient = null;
let videoStream = null;
const API_BASE = 'http://localhost:5000/api';

// ==================== 缓存管理 ====================
const CACHE_KEYS = {
    TODAY_PLAN: 'diet_plan_today',
    REMINDERS: 'reminders_settings',
    CACHE_TIMESTAMP: 'cache_timestamp'
};

const CACHE_EXPIRY = {
    TODAY_PLAN: 5 * 60 * 1000, // 5分钟
    REMINDERS: 10 * 60 * 1000  // 10分钟
};

// 缓存工具函数
const CacheManager = {
    // 设置缓存
    set(key, data, patientId = null) {
        try {
            const cacheKey = patientId ? `${key}_${patientId}` : key;
            const cacheData = {
                data: data,
                timestamp: Date.now(),
                patientId: patientId
            };
            localStorage.setItem(cacheKey, JSON.stringify(cacheData));
            console.log(`缓存已保存: ${cacheKey}`);
            return true;
        } catch (error) {
            console.error('保存缓存失败:', error);
            return false;
        }
    },
    
    // 获取缓存
    get(key, patientId = null, expiryTime = null) {
        try {
            const cacheKey = patientId ? `${key}_${patientId}` : key;
            const cached = localStorage.getItem(cacheKey);
            
            if (!cached) {
                console.log(`缓存未找到: ${cacheKey}`);
                return null;
            }
            
            const cacheData = JSON.parse(cached);
            
            // 检查是否过期
            if (expiryTime) {
                const age = Date.now() - cacheData.timestamp;
                if (age > expiryTime) {
                    console.log(`缓存已过期: ${cacheKey}, 年龄: ${Math.round(age / 1000)}秒`);
                    this.remove(key, patientId);
                    return null;
                }
            }
            
            // 检查病人ID是否匹配
            if (patientId && cacheData.patientId !== patientId) {
                console.log(`缓存病人ID不匹配: ${cacheKey}`);
                return null;
            }
            
            console.log(`缓存命中: ${cacheKey}`);
            return cacheData.data;
        } catch (error) {
            console.error('读取缓存失败:', error);
            return null;
        }
    },
    
    // 删除缓存
    remove(key, patientId = null) {
        try {
            const cacheKey = patientId ? `${key}_${patientId}` : key;
            localStorage.removeItem(cacheKey);
            console.log(`缓存已删除: ${cacheKey}`);
            return true;
        } catch (error) {
            console.error('删除缓存失败:', error);
            return false;
        }
    },
    
    // 清除所有缓存
    clearAll() {
        try {
            const keysToRemove = [];
            for (let i = 0; i < localStorage.length; i++) {
                const key = localStorage.key(i);
                if (key && (key.startsWith(CACHE_KEYS.TODAY_PLAN) || 
                           key.startsWith(CACHE_KEYS.REMINDERS))) {
                    keysToRemove.push(key);
                }
            }
            
            keysToRemove.forEach(key => localStorage.removeItem(key));
            console.log(`已清除 ${keysToRemove.length} 个缓存项`);
            return true;
        } catch (error) {
            console.error('清除缓存失败:', error);
            return false;
        }
    },
    
    // 清除指定病人的所有缓存
    clearPatientCache(patientId) {
        try {
            const keysToRemove = [];
            for (let i = 0; i < localStorage.length; i++) {
                const key = localStorage.key(i);
                if (key && key.endsWith(`_${patientId}`)) {
                    keysToRemove.push(key);
                }
            }
            
            keysToRemove.forEach(key => localStorage.removeItem(key));
            console.log(`已清除病人 ${patientId} 的 ${keysToRemove.length} 个缓存项`);
            return true;
        } catch (error) {
            console.error('清除病人缓存失败:', error);
            return false;
        }
    },
    
    // 检查缓存是否有效
    isValid(key, patientId = null, expiryTime = null) {
        const cached = this.get(key, patientId, expiryTime);
        return cached !== null;
    },
    
    // 更新缓存（如果存在）
    update(key, data, patientId = null) {
        const cacheKey = patientId ? `${key}_${patientId}` : key;
        const existing = localStorage.getItem(cacheKey);
        
        if (existing) {
            return this.set(key, data, patientId);
        }
        
        return false;
    }
};

// ==================== 自定义弹窗函数 ====================
function showMessage(title, message, type = 'info', showCancel = false) {
    return new Promise((resolve) => {
        const modal = document.getElementById('messageModal');
        const icon = document.getElementById('messageIcon');
        const titleEl = document.getElementById('messageTitle');
        const textEl = document.getElementById('messageText');
        const okBtn = document.getElementById('messageOkBtn');
        const cancelBtn = document.getElementById('messageCancelBtn');
        
        // 设置图标
        const icons = {
            success: '✓',
            error: '✕',
            warning: '⚠',
            info: 'ℹ',
            question: '?'
        };
        
        icon.textContent = icons[type] || icons.info;
        icon.className = `message-icon ${type}`;
        
        // 设置内容
        titleEl.textContent = title;
        textEl.textContent = message;
        
        // 设置按钮
        if (showCancel) {
            cancelBtn.style.display = 'inline-block';
        } else {
            cancelBtn.style.display = 'none';
        }
        
        // 显示弹窗
        modal.style.display = 'block';
        
        // 确定按钮
        const handleOk = () => {
            modal.style.display = 'none';
            okBtn.removeEventListener('click', handleOk);
            cancelBtn.removeEventListener('click', handleCancel);
            resolve(true);
        };
        
        // 取消按钮
        const handleCancel = () => {
            modal.style.display = 'none';
            okBtn.removeEventListener('click', handleOk);
            cancelBtn.removeEventListener('click', handleCancel);
            resolve(false);
        };
        
        okBtn.addEventListener('click', handleOk);
        cancelBtn.addEventListener('click', handleCancel);
    });
}

// 快捷方法
const showSuccess = (message) => showMessage('成功', message, 'success');
const showError = (message) => showMessage('错误', message, 'error');
const showWarning = (message) => showMessage('警告', message, 'warning');
const showInfo = (message) => showMessage('提示', message, 'info');
const showConfirm = (message) => showMessage('确认', message, 'question', true);

// ==================== 页面初始化 ====================
document.addEventListener('DOMContentLoaded', () => {
    console.log('页面加载完成，开始初始化...');
    
    // 清理过期缓存
    cleanupExpiredCache();
    
    loadPatients();
    initTabs();
    initEventListeners();
    
    // 启动提醒检查
    startReminderCheck();
    
    // 每天清理一次过期的提醒记录
    cleanupOldReminderRecords();
    setInterval(cleanupOldReminderRecords, 24 * 60 * 60 * 1000); // 每24小时
    
    // 每小时清理一次过期缓存
    setInterval(cleanupExpiredCache, 60 * 60 * 1000); // 每小时
});

// 清理过期缓存
function cleanupExpiredCache() {
    try {
        const now = Date.now();
        const keysToRemove = [];
        
        // 遍历localStorage查找过期的缓存
        for (let i = 0; i < localStorage.length; i++) {
            const key = localStorage.key(i);
            if (!key) continue;
            
            // 只处理我们的缓存键
            if (key.startsWith(CACHE_KEYS.TODAY_PLAN) || 
                key.startsWith(CACHE_KEYS.REMINDERS)) {
                
                try {
                    const cached = localStorage.getItem(key);
                    if (cached) {
                        const cacheData = JSON.parse(cached);
                        
                        // 检查今日计划缓存是否过期（超过5分钟）
                        if (key.startsWith(CACHE_KEYS.TODAY_PLAN)) {
                            const age = now - cacheData.timestamp;
                            if (age > CACHE_EXPIRY.TODAY_PLAN) {
                                keysToRemove.push(key);
                            }
                        }
                        
                        // 检查提醒设置缓存是否过期（超过10分钟）
                        if (key.startsWith(CACHE_KEYS.REMINDERS)) {
                            const age = now - cacheData.timestamp;
                            if (age > CACHE_EXPIRY.REMINDERS) {
                                keysToRemove.push(key);
                            }
                        }
                    }
                } catch (e) {
                    // 如果解析失败，删除这个缓存
                    keysToRemove.push(key);
                }
            }
        }
        
        // 删除过期缓存
        keysToRemove.forEach(key => {
            localStorage.removeItem(key);
        });
        
        if (keysToRemove.length > 0) {
            console.log(`已清理 ${keysToRemove.length} 个过期缓存项`);
        }
    } catch (error) {
        console.error('清理过期缓存失败:', error);
    }
}

// ==================== 病人管理 ====================
async function loadPatients() {
    console.log('开始加载病人列表...');
    try {
        const response = await fetch(`${API_BASE}/patients`);
        console.log('API响应状态:', response.status);
        
        const patients = await response.json();
        console.log('获取到病人数据:', patients);
        
        const select = document.getElementById('patientSelect');
        patients.forEach(patient => {
            const option = document.createElement('option');
            option.value = patient.id;
            option.textContent = `${patient.name} (${patient.age}岁)`;
            select.appendChild(option);
        });
        
        console.log('病人列表加载成功');
    } catch (error) {
        console.error('加载病人列表失败:', error);
        await showError('加载病人列表失败: ' + error.message);
    }
}

async function onPatientChange(e) {
    const patientId = parseInt(e.target.value);
    if (!patientId) {
        currentPatient = null;
        localStorage.removeItem('currentPatient'); // 清除localStorage
        document.getElementById('patientInfo').innerHTML = '';
        return;
    }
    
    try {
        // 如果切换到不同的病人，清除旧病人的缓存
        if (currentPatient && currentPatient.id !== patientId) {
            CacheManager.clearPatientCache(currentPatient.id);
            console.log(`已清除病人 ${currentPatient.id} 的缓存`);
        }
        
        const response = await fetch(`${API_BASE}/patient/${patientId}`);
        currentPatient = await response.json();
        
        // 保存到localStorage，供其他页面使用
        localStorage.setItem('currentPatient', JSON.stringify(currentPatient));
        console.log('病人信息已保存到localStorage');
        
        displayPatientInfo(currentPatient);
        
        // 加载提醒设置
        await loadReminders();
        
        // 加载今日饮食计划，如果没有则自动生成
        await checkAndLoadTodayPlan();
    } catch (error) {
        console.error('获取病人信息失败:', error);
    }
}

function displayPatientInfo(patient) {
    const infoDiv = document.getElementById('patientInfo');
    infoDiv.innerHTML = `
        <h3>${patient.name}的健康档案</h3>
        <p><strong>年龄:</strong> ${patient.age}岁</p>
        <p><strong>疾病:</strong> ${patient.conditions.join('、')}</p>
        <p><strong>过敏史:</strong> ${patient.allergies.length > 0 ? patient.allergies.join('、') : '无'}</p>
        <p><strong>饮食限制:</strong> ${patient.restrictions.length > 0 ? patient.restrictions.join('、') : '无'}</p>
    `;
}

// ==================== 标签页管理 ====================
function initTabs() {
    const tabBtns = document.querySelectorAll('.tab-btn');
    tabBtns.forEach(btn => {
        btn.addEventListener('click', () => {
            const tabName = btn.dataset.tab;
            switchTab(tabName);
        });
    });
}

function switchTab(tabName) {
    document.querySelectorAll('.tab-btn').forEach(btn => {
        btn.classList.remove('active');
    });
    document.querySelectorAll('.tab-content').forEach(content => {
        content.classList.remove('active');
    });
    
    document.querySelector(`[data-tab="${tabName}"]`).classList.add('active');
    document.getElementById(tabName).classList.add('active');
}

// ==================== 功能1: AI推荐 ====================
async function getRecommendations() {
    if (!currentPatient) {
        await showWarning('请先选择病人');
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
            // 尝试解析JSON格式的推荐结果
            let htmlContent = '';
            try {
                const recommendations = JSON.parse(result.recommendations);
                htmlContent = formatRecommendations(recommendations, result.patient_name);
            } catch (e) {
                // 如果不是JSON格式，直接显示文本
                htmlContent = `
                    <h3>为 ${result.patient_name} 推荐的水果</h3>
                    <div class="recommendation-text">
                        ${result.recommendations.replace(/\n/g, '<br>')}
                    </div>
                `;
            }
            resultDiv.innerHTML = htmlContent;
        } else {
            resultDiv.innerHTML = `<div class="error">推荐失败: ${result.error}</div>`;
        }
    } catch (error) {
        resultDiv.innerHTML = `<div class="error">请求失败: ${error.message}</div>`;
    }
}

function formatRecommendations(data, patientName) {
    let html = `<h3>🍎 为 ${patientName} 推荐的水果</h3>`;
    
    // 推荐的水果
    if (data.recommended_fruits && data.recommended_fruits.length > 0) {
        html += '<div class="fruit-section recommended">';
        html += '<h4>✅ 推荐食用</h4>';
        html += '<div class="fruit-grid">';
        
        data.recommended_fruits.forEach(fruit => {
            html += `
                <div class="fruit-card recommended-card">
                    <div class="fruit-name">${fruit.name}</div>
                    <div class="fruit-reason">${fruit.reason}</div>
                    <div class="fruit-intake">💡 ${fruit.daily_intake}</div>
                </div>
            `;
        });
        
        html += '</div></div>';
    }
    
    // 需要避免的水果
    if (data.avoid_fruits && data.avoid_fruits.length > 0) {
        html += '<div class="fruit-section avoid">';
        html += '<h4>⚠️ 需要避免</h4>';
        html += '<div class="fruit-grid">';
        
        data.avoid_fruits.forEach(fruit => {
            html += `
                <div class="fruit-card avoid-card">
                    <div class="fruit-name">${fruit.name}</div>
                    <div class="fruit-reason">${fruit.reason}</div>
                </div>
            `;
        });
        
        html += '</div></div>';
    }
    
    return html;
}

// ==================== 功能2: 实时识别 ====================
async function startCamera() {
    try {
        videoStream = await navigator.mediaDevices.getUserMedia({ 
            video: { width: 640, height: 480 } 
        });
        
        const video = document.getElementById('video');
        const img = document.getElementById('uploadedImage');
        
        video.srcObject = videoStream;
        video.style.display = 'block';
        img.style.display = 'none';
        
        document.getElementById('startCameraBtn').disabled = true;
        document.getElementById('captureBtn').disabled = false;
        document.getElementById('stopCameraBtn').disabled = false;
    } catch (error) {
        await showError('无法访问摄像头: ' + error.message);
    }
}

function stopCamera() {
    if (videoStream) {
        videoStream.getTracks().forEach(track => track.stop());
        videoStream = null;
        
        document.getElementById('video').srcObject = null;
        document.getElementById('startCameraBtn').disabled = false;
        document.getElementById('captureBtn').disabled = true;
        document.getElementById('stopCameraBtn').disabled = true;
    }
}

async function captureAndDetect() {
    const video = document.getElementById('video');
    const canvas = document.getElementById('canvas');
    const context = canvas.getContext('2d');
    
    canvas.width = video.videoWidth;
    canvas.height = video.videoHeight;
    context.drawImage(video, 0, 0);
    
    canvas.toBlob(async (blob) => {
        await detectFruit(blob);
    }, 'image/jpeg');
}

async function uploadAndDetect(e) {
    const file = e.target.files[0];
    if (file) {
        // 显示上传的图片
        const reader = new FileReader();
        reader.onload = function(event) {
            const img = document.getElementById('uploadedImage');
            const video = document.getElementById('video');
            
            img.src = event.target.result;
            img.style.display = 'block';
            video.style.display = 'none';
        };
        reader.readAsDataURL(file);
        
        // 进行识别
        await detectFruit(file);
    }
}

async function detectFruit(imageBlob) {
    if (!currentPatient) {
        await showWarning('请先选择病人');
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
            const confidencePercent = (detection.confidence * 100).toFixed(2);
            const isLowConfidence = detection.confidence < 0.7;
            
            resultDiv.innerHTML = `
                <div class="success">
                    <h3>识别结果</h3>
                    <div class="detection-info">
                        <p><strong>🍎 识别水果:</strong> ${detection.fruit}</p>
                        <p><strong>📊 置信度:</strong> ${confidencePercent}%</p>
                        ${isLowConfidence ? '<p style="color: #dc3545;">⚠️ 置信度较低，建议手动确认</p>' : ''}
                    </div>
                    <div style="margin-top: 15px; padding: 10px; background: #fff3cd; border-radius: 6px; border-left: 4px solid #ffc107;">
                        <p style="margin: 0; color: #856404;">
                            💡 <strong>提示：</strong>当前使用的YOLO模型对水果识别有限。
                            如识别不准确，请到"安全检查"标签页手动输入水果名称。
                        </p>
                    </div>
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

// ==================== 功能3: 安全检查 ====================
async function checkSafety() {
    if (!currentPatient) {
        await showWarning('请先选择病人');
        return;
    }
    
    const fruitName = document.getElementById('fruitInput').value.trim();
    if (!fruitName) {
        await showWarning('请输入水果名称');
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

// ==================== 警告弹窗 ====================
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
    playAlertSound();
}

function closeModal() {
    document.getElementById('alertModal').style.display = 'none';
}

function playAlertSound() {
    const audio = new Audio('data:audio/wav;base64,UklGRnoGAABXQVZFZm10IBAAAAABAAEAQB8AAEAfAAABAAgAZGF0YQoGAACBhYqFbF1fdJivrJBhNjVgodDbq2EcBj+a2/LDciUFLIHO8tiJNwgZaLvt559NEAxQp+PwtmMcBjiR1/LMeSwFJHfH8N2QQAoUXrTp66hVFApGn+DyvmwhBSuBzvLZiTYIGGS57OihUBELTKXh8bllHAU2jdXvzn0vBSh+zPDajzsKElyx6OyrWBUIQ5zd8sFuJAUuhM/z24k2CBhku+zooVARC0yl4fG5ZRwFNo3V7859LwUofsz');
    audio.play().catch(() => {});
}

// ==================== 病人管理功能 ====================
function openPatientManage() {
    const modal = document.getElementById('patientManageModal');
    modal.style.display = 'block';
    loadPatientList();
}

function closePatientManage() {
    document.getElementById('patientManageModal').style.display = 'none';
}

async function loadPatientList() {
    try {
        const response = await fetch(`${API_BASE}/patients`);
        const patients = await response.json();
        
        const listDiv = document.getElementById('patientList');
        
        if (patients.length === 0) {
            listDiv.innerHTML = '<p style="text-align: center; color: #999;">暂无病人数据</p>';
            return;
        }
        
        listDiv.innerHTML = patients.map(patient => `
            <div class="patient-item">
                <div class="patient-item-info">
                    <h4>${patient.name}</h4>
                    <p>年龄: ${patient.age}岁 | 性别: ${patient.gender || '未知'}</p>
                    <p>疾病: ${patient.conditions.join('、') || '无'}</p>
                    <p>过敏: ${patient.allergies.join('、') || '无'}</p>
                </div>
                <div class="patient-item-actions">
                    <button class="btn btn-danger btn-sm" onclick="deletePatient(${patient.id}, '${patient.name}')">删除</button>
                </div>
            </div>
        `).join('');
        
    } catch (error) {
        console.error('加载病人列表失败:', error);
        await showError('加载病人列表失败: ' + error.message);
    }
}

async function addPatient(e) {
    e.preventDefault();
    
    const name = document.getElementById('newPatientName').value.trim();
    const age = parseInt(document.getElementById('newPatientAge').value);
    const gender = document.getElementById('newPatientGender').value;
    const phone = document.getElementById('newPatientPhone').value.trim();
    const conditions = document.getElementById('newPatientConditions').value.trim();
    const allergies = document.getElementById('newPatientAllergies').value.trim();
    const restrictions = document.getElementById('newPatientRestrictions').value.trim();
    
    if (!name || !age) {
        await showWarning('请填写姓名和年龄');
        return;
    }
    
    const patientData = {
        name,
        age,
        gender,
        phone,
        conditions: conditions ? conditions.split(',').map(s => s.trim()).filter(s => s) : [],
        allergies: allergies ? allergies.split(',').map(s => s.trim()).filter(s => s) : [],
        restrictions: restrictions ? restrictions.split(',').map(s => s.trim()).filter(s => s) : []
    };
    
    try {
        const response = await fetch(`${API_BASE}/patient`, {
            method: 'POST',
            headers: { 'Content-Type': 'application/json' },
            body: JSON.stringify(patientData)
        });
        
        const result = await response.json();
        
        if (result.success) {
            await showSuccess('病人添加成功！');
            
            // 清空表单
            document.getElementById('addPatientForm').reset();
            
            // 刷新病人列表
            await loadPatientList();
            await refreshPatientSelect();
        } else {
            await showError('添加失败: ' + result.error);
        }
    } catch (error) {
        await showError('添加失败: ' + error.message);
    }
}

async function deletePatient(patientId, patientName) {
    const confirmed = await showConfirm(`确定要删除病人 "${patientName}" 吗？\n此操作不可恢复！`);
    if (!confirmed) {
        return;
    }
    
    try {
        const response = await fetch(`${API_BASE}/patient/${patientId}`, {
            method: 'DELETE'
        });
        
        const result = await response.json();
        
        if (result.success) {
            await showSuccess(result.message);
            
            // 如果删除的是当前选中的病人，清空选择
            if (currentPatient && currentPatient.id === patientId) {
                currentPatient = null;
                document.getElementById('patientInfo').innerHTML = '';
                document.getElementById('patientSelect').value = '';
            }
            
            // 刷新病人列表
            await loadPatientList();
            await refreshPatientSelect();
        } else {
            await showError('删除失败: ' + result.error);
        }
    } catch (error) {
        await showError('删除失败: ' + error.message);
    }
}

async function refreshPatientSelect() {
    try {
        const response = await fetch(`${API_BASE}/patients`);
        const patients = await response.json();
        
        const select = document.getElementById('patientSelect');
        const currentValue = select.value;
        
        // 清空选项
        select.innerHTML = '<option value="">请选择病人...</option>';
        
        // 重新添加选项
        patients.forEach(patient => {
            const option = document.createElement('option');
            option.value = patient.id;
            option.textContent = `${patient.name} (${patient.age}岁)`;
            select.appendChild(option);
        });
        
        // 恢复之前的选择（如果还存在）
        if (currentValue && patients.find(p => p.id == currentValue)) {
            select.value = currentValue;
        }
        
    } catch (error) {
        console.error('刷新病人列表失败:', error);
    }
}

// ==================== AI Chat Assistant ====================
let conversationHistory = [];
let recognition = null;
let synthesis = window.speechSynthesis;
let isRecording = false;
let isSpeaking = false;

// Initialize speech recognition
function initSpeechRecognition() {
    if ('webkitSpeechRecognition' in window || 'SpeechRecognition' in window) {
        const SpeechRecognition = window.SpeechRecognition || window.webkitSpeechRecognition;
        recognition = new SpeechRecognition();
        recognition.lang = 'zh-CN';
        recognition.continuous = false;
        recognition.interimResults = false;
        
        recognition.onresult = (event) => {
            const transcript = event.results[0][0].transcript;
            document.getElementById('chatInput').value = transcript;
            isRecording = false;
            document.getElementById('voiceBtn').classList.remove('recording');
        };
        
        recognition.onerror = (event) => {
            console.error('Speech recognition error:', event.error);
            isRecording = false;
            document.getElementById('voiceBtn').classList.remove('recording');
            showError('语音识别失败: ' + event.error);
        };
        
        recognition.onend = () => {
            isRecording = false;
            document.getElementById('voiceBtn').classList.remove('recording');
        };
    }
}

async function loadQuickQuestions() {
    try {
        const response = await fetch(`${API_BASE}/chat/suggestions`);
        const data = await response.json();
        
        const container = document.getElementById('quickQuestions');
        container.innerHTML = data.suggestions.map(q => 
            `<button class="quick-question-btn" onclick="askQuestion('${q.replace(/'/g, "\\'")}')">${q}</button>`
        ).join('');
    } catch (error) {
        console.error('Failed to load quick questions:', error);
    }
}

function askQuestion(question) {
    document.getElementById('chatInput').value = question;
    sendMessage();
}

async function sendMessage() {
    const input = document.getElementById('chatInput');
    const message = input.value.trim();
    
    if (!message) {
        await showWarning('请输入消息');
        return;
    }
    
    // Add user message to chat
    addMessageToChat('user', message);
    input.value = '';
    
    // Show typing indicator
    showTypingIndicator();
    
    try {
        const response = await fetch(`${API_BASE}/chat`, {
            method: 'POST',
            headers: { 'Content-Type': 'application/json' },
            body: JSON.stringify({
                message: message,
                history: conversationHistory,
                patient_id: currentPatient ? currentPatient.id : null
            })
        });
        
        const data = await response.json();
        
        // Remove typing indicator
        removeTypingIndicator();
        
        if (data.success) {
            // Add AI response to chat
            addMessageToChat('assistant', data.message);
            
            // Update conversation history
            conversationHistory.push({ role: 'user', content: message });
            conversationHistory.push({ role: 'assistant', content: data.message });
            
            // Keep only last 10 messages
            if (conversationHistory.length > 20) {
                conversationHistory = conversationHistory.slice(-20);
            }
        } else {
            addMessageToChat('assistant', '抱歉，我遇到了一个错误，请重试。');
        }
    } catch (error) {
        removeTypingIndicator();
        addMessageToChat('assistant', '网络错误，请检查您的连接。');
        console.error('Chat error:', error);
    }
}

function addMessageToChat(role, message) {
    const messagesContainer = document.getElementById('chatMessages');
    const messageDiv = document.createElement('div');
    messageDiv.className = `chat-message ${role}`;
    
    const avatar = role === 'user' ? '👤' : '🤖';
    const time = new Date().toLocaleTimeString('zh-CN', { hour: '2-digit', minute: '2-digit' });
    
    messageDiv.innerHTML = `
        <div class="chat-avatar">${avatar}</div>
        <div>
            <div class="chat-bubble">${message}</div>
            <div class="chat-timestamp">${time}</div>
        </div>
    `;
    
    messagesContainer.appendChild(messageDiv);
    messagesContainer.scrollTop = messagesContainer.scrollHeight;
}

function showTypingIndicator() {
    const messagesContainer = document.getElementById('chatMessages');
    const typingDiv = document.createElement('div');
    typingDiv.className = 'chat-message assistant typing-indicator-msg';
    typingDiv.id = 'typingIndicator';
    typingDiv.innerHTML = `
        <div class="chat-avatar">🤖</div>
        <div class="chat-bubble">
            <div class="typing-indicator">
                <div class="typing-dot"></div>
                <div class="typing-dot"></div>
                <div class="typing-dot"></div>
            </div>
        </div>
    `;
    messagesContainer.appendChild(typingDiv);
    messagesContainer.scrollTop = messagesContainer.scrollHeight;
}

function removeTypingIndicator() {
    const indicator = document.getElementById('typingIndicator');
    if (indicator) {
        indicator.remove();
    }
}

function startVoiceRecognition() {
    if (!recognition) {
        showError('您的浏览器不支持语音识别');
        return;
    }
    
    if (isRecording) {
        recognition.stop();
        return;
    }
    
    isRecording = true;
    document.getElementById('voiceBtn').classList.add('recording');
    recognition.start();
}

function speakLastMessage() {
    const messages = document.querySelectorAll('.chat-message.assistant .chat-bubble');
    if (messages.length === 0) {
        showWarning('没有可播报的消息');
        return;
    }
    
    const lastMessage = messages[messages.length - 1].textContent;
    speakText(lastMessage);
}

function speakText(text) {
    if (isSpeaking) {
        synthesis.cancel();
        isSpeaking = false;
        return;
    }
    
    const utterance = new SpeechSynthesisUtterance(text);
    utterance.lang = 'zh-CN';
    utterance.rate = 1.0;
    utterance.pitch = 1.0;
    
    utterance.onstart = () => {
        isSpeaking = true;
        document.getElementById('speakBtn').style.background = 'linear-gradient(135deg, #eb3349 0%, #f45c43 100%)';
    };
    
    utterance.onend = () => {
        isSpeaking = false;
        document.getElementById('speakBtn').style.background = '';
    };
    
    synthesis.speak(utterance);
}

function clearChat() {
    conversationHistory = [];
    document.getElementById('chatMessages').innerHTML = '';
    addMessageToChat('assistant', '您好！我是您的健康助手，很高兴为您服务。请问有什么可以帮助您的吗？');
}

// ==================== 提醒设置功能 ====================
let notificationPermission = false;

// 请求通知权限
async function requestNotificationPermission() {
    if (!('Notification' in window)) {
        await showWarning('您的浏览器不支持通知功能');
        return false;
    }
    
    if (Notification.permission === 'granted') {
        notificationPermission = true;
        return true;
    }
    
    if (Notification.permission !== 'denied') {
        const permission = await Notification.requestPermission();
        notificationPermission = permission === 'granted';
        
        if (notificationPermission) {
            await showSuccess('通知权限已授权！');
        } else {
            await showWarning('通知权限被拒绝，将无法接收提醒');
        }
        
        return notificationPermission;
    }
    
    await showWarning('通知权限已被拒绝，请在浏览器设置中允许通知');
    return false;
}

// 加载提醒设置
async function loadReminders() {
    if (!currentPatient) {
        return;
    }
    
    try {
        // 尝试从缓存加载
        const cachedReminders = CacheManager.get(
            CACHE_KEYS.REMINDERS, 
            currentPatient.id, 
            CACHE_EXPIRY.REMINDERS
        );
        
        if (cachedReminders) {
            console.log('从缓存加载提醒设置');
            displayReminders(cachedReminders);
            return;
        }
        
        // 缓存未命中，从API加载
        console.log('从API加载提醒设置');
        const response = await fetch(`${API_BASE}/reminders?patient_id=${currentPatient.id}`);
        const data = await response.json();
        
        if (data.success && data.reminders) {
            // 保存到缓存
            CacheManager.set(CACHE_KEYS.REMINDERS, data.reminders, currentPatient.id);
            
            // 显示提醒设置
            displayReminders(data.reminders);
            
            console.log('提醒设置加载成功');
        }
    } catch (error) {
        console.error('加载提醒设置失败:', error);
        // 使用默认值，不显示错误
    }
}

// 显示提醒设置（辅助函数）
function displayReminders(reminders) {
    reminders.forEach(reminder => {
        const timeInput = document.getElementById(`${reminder.meal_time}ReminderTime`);
        const enabledCheckbox = document.getElementById(`${reminder.meal_time}ReminderEnabled`);
        
        if (timeInput && enabledCheckbox) {
            timeInput.value = reminder.reminder_time.substring(0, 5); // HH:MM format
            enabledCheckbox.checked = reminder.enabled;
        }
    });
}

// 保存提醒设置
async function saveReminders() {
    if (!currentPatient) {
        await showWarning('请先选择病人');
        return;
    }
    
    const mealTimes = ['breakfast', 'lunch', 'dinner'];
    const updates = [];
    
    for (const mealTime of mealTimes) {
        const timeInput = document.getElementById(`${mealTime}ReminderTime`);
        const enabledCheckbox = document.getElementById(`${mealTime}ReminderEnabled`);
        
        if (timeInput && enabledCheckbox) {
            updates.push({
                meal_time: mealTime,
                time: timeInput.value,
                enabled: enabledCheckbox.checked
            });
        }
    }
    
    try {
        let allSuccess = true;
        const savedReminders = [];
        
        for (const update of updates) {
            const response = await fetch(`${API_BASE}/reminders/${update.meal_time}`, {
                method: 'PUT',
                headers: {
                    'Content-Type': 'application/json'
                },
                body: JSON.stringify({
                    patient_id: currentPatient.id,
                    time: update.time,
                    enabled: update.enabled
                })
            });
            
            const data = await response.json();
            if (!data.success) {
                allSuccess = false;
                console.error(`保存${update.meal_time}提醒失败:`, data.error);
            } else if (data.reminder) {
                savedReminders.push(data.reminder);
            }
        }
        
        if (allSuccess) {
            // 更新缓存
            if (savedReminders.length > 0) {
                CacheManager.set(CACHE_KEYS.REMINDERS, savedReminders, currentPatient.id);
                console.log('提醒设置缓存已更新');
            }
            
            await showSuccess('提醒设置已保存！');
            
            // 如果有启用的提醒，请求通知权限
            const hasEnabled = updates.some(u => u.enabled);
            if (hasEnabled && !notificationPermission) {
                await requestNotificationPermission();
            }
        } else {
            await showError('部分提醒设置保存失败，请重试');
        }
    } catch (error) {
        console.error('保存提醒设置失败:', error);
        await showError('保存提醒设置失败: ' + error.message);
    }
}

// 测试通知
async function testNotification() {
    if (!currentPatient) {
        await showWarning('请先选择病人');
        return;
    }
    
    // 请求权限
    const hasPermission = await requestNotificationPermission();
    if (!hasPermission) {
        return;
    }
    
    // 发送测试通知
    try {
        const notification = new Notification('🍎 饮食提醒测试', {
            body: '这是一条测试通知。如果您看到这条消息，说明通知功能正常工作！',
            icon: '/images/fruit-icon.png',
            badge: '/images/badge.png',
            tag: 'test-reminder',
            requireInteraction: false
        });
        
        notification.onclick = function() {
            window.focus();
            notification.close();
        };
        
        await showSuccess('测试通知已发送！');
    } catch (error) {
        console.error('发送测试通知失败:', error);
        await showError('发送测试通知失败: ' + error.message);
    }
}

// ==================== 事件监听 ====================
function initEventListeners() {
    // 病人选择
    document.getElementById('patientSelect').addEventListener('change', onPatientChange);
    
    // 病人管理
    document.getElementById('managePatientBtn').addEventListener('click', openPatientManage);
    document.querySelector('.close-manage').addEventListener('click', closePatientManage);
    document.getElementById('addPatientForm').addEventListener('submit', addPatient);
    
    // 功能1: AI推荐
    document.getElementById('getRecommendBtn').addEventListener('click', getRecommendations);
    
    // 功能2: 实时识别
    document.getElementById('startCameraBtn').addEventListener('click', startCamera);
    document.getElementById('captureBtn').addEventListener('click', captureAndDetect);
    document.getElementById('stopCameraBtn').addEventListener('click', stopCamera);
    document.getElementById('uploadBtn').addEventListener('click', () => {
        document.getElementById('uploadImage').click();
    });
    document.getElementById('uploadImage').addEventListener('change', uploadAndDetect);
    
    // 功能3: 安全检查
    document.getElementById('checkSafetyBtn').addEventListener('click', checkSafety);
    
    // 功能4: 提醒设置
    document.getElementById('saveRemindersBtn').addEventListener('click', saveReminders);
    document.getElementById('testNotificationBtn').addEventListener('click', testNotification);
    
    // 功能5: AI Chat
    initSpeechRecognition();
    loadQuickQuestions();
    document.getElementById('sendBtn').addEventListener('click', sendMessage);
    document.getElementById('chatInput').addEventListener('keypress', (e) => {
        if (e.key === 'Enter') sendMessage();
    });
    document.getElementById('voiceBtn').addEventListener('click', startVoiceRecognition);
    document.getElementById('speakBtn').addEventListener('click', speakLastMessage);
    document.getElementById('clearChatBtn').addEventListener('click', clearChat);
    
    // Initialize chat with welcome message
    addMessageToChat('assistant', '您好！我是您的健康助手，很高兴为您服务。请问有什么可以帮助您的吗？');
    
    // 功能6: 历史记录
    initHistoryFeature();
    
    // 功能7: 饮食计划
    initDietPlanFeature();
    
    // 功能8: 统计报告
    initStatisticsFeature();
    
    // 警告弹窗
    document.querySelector('.close').addEventListener('click', closeModal);
    
    // 点击弹窗外部关闭
    window.addEventListener('click', (e) => {
        const alertModal = document.getElementById('alertModal');
        const manageModal = document.getElementById('patientManageModal');
        
        if (e.target === alertModal) {
            closeModal();
        }
        if (e.target === manageModal) {
            closePatientManage();
        }
    });
    
    console.log('所有事件监听器已初始化');
}


// ==================== 历史记录功能 ====================

// 初始化历史记录功能
function initHistoryFeature() {
    const historyDateInput = document.getElementById('historyDate');
    const loadHistoryBtn = document.getElementById('loadHistoryBtn');
    const quickDateBtns = document.querySelectorAll('.quick-dates .btn');
    
    // 设置默认日期为昨天
    const yesterday = new Date();
    yesterday.setDate(yesterday.getDate() - 1);
    historyDateInput.value = formatDate(yesterday);
    
    // 加载历史记录按钮
    if (loadHistoryBtn) {
        loadHistoryBtn.addEventListener('click', loadHistory);
    }
    
    // 快捷日期按钮
    quickDateBtns.forEach(btn => {
        btn.addEventListener('click', () => {
            const daysAgo = parseInt(btn.dataset.days);
            const date = new Date();
            date.setDate(date.getDate() - daysAgo);
            historyDateInput.value = formatDate(date);
            loadHistory();
        });
    });
}

// 加载历史记录
async function loadHistory() {
    if (!currentPatient) {
        await showWarning('请先选择病人');
        return;
    }
    
    const historyDate = document.getElementById('historyDate').value;
    if (!historyDate) {
        await showWarning('请选择日期');
        return;
    }
    
    try {
        // 显示加载状态
        const historyContent = document.getElementById('historyContent');
        historyContent.innerHTML = '<div class="loading">加载中...</div>';
        
        // 获取历史计划
        const planResponse = await fetch(`${API_BASE}/diet-plan/history?patient_id=${currentPatient.id}&days=30`);
        const planData = await planResponse.json();
        
        if (!planData.success) {
            throw new Error(planData.error || '获取历史计划失败');
        }
        
        // 获取当天的摄入记录
        const intakeResponse = await fetch(`${API_BASE}/intake/daily?patient_id=${currentPatient.id}&date=${historyDate}`);
        const intakeData = await intakeResponse.json();
        
        if (!intakeData.success) {
            throw new Error(intakeData.error || '获取摄入记录失败');
        }
        
        // 查找指定日期的计划
        const selectedPlan = planData.history.find(h => h.date === historyDate);
        
        if (!selectedPlan || !selectedPlan.plan) {
            showEmptyHistory('该日期没有饮食计划记录');
            return;
        }
        
        // 显示历史记录（传入 plan 对象而不是整个 selectedPlan）
        displayHistoryDetails(selectedPlan.plan, intakeData.records, historyDate);
        
    } catch (error) {
        console.error('加载历史记录失败:', error);
        await showError('加载历史记录失败: ' + error.message);
        showEmptyHistory('加载失败，请重试');
    }
}

// 显示空历史记录
function showEmptyHistory(message) {
    const historyContent = document.getElementById('historyContent');
    const historyDetails = document.getElementById('historyDetails');
    
    historyContent.innerHTML = `
        <div class="history-empty">
            <div class="empty-icon">📋</div>
            <p>${message}</p>
        </div>
    `;
    historyDetails.style.display = 'none';
}

// 显示历史记录详情
function displayHistoryDetails(plan, intakeRecords, date) {
    const historyContent = document.getElementById('historyContent');
    const historyDetails = document.getElementById('historyDetails');
    
    // 隐藏空状态，显示详情
    historyContent.innerHTML = '';
    historyDetails.style.display = 'block';
    
    // 显示日期
    const historyDateDisplay = document.getElementById('historyDateDisplay');
    historyDateDisplay.textContent = formatDateChinese(date);
    
    // 计算完成率
    const stats = calculateCompletionStats(plan, intakeRecords);
    
    // 显示完成率
    const completionRate = document.getElementById('completionRate');
    const completionProgress = document.getElementById('completionProgress');
    completionRate.textContent = `${stats.completionRate}%`;
    completionProgress.style.width = `${stats.completionRate}%`;
    
    // 根据完成率设置颜色
    if (stats.completionRate >= 80) {
        completionProgress.style.background = 'linear-gradient(90deg, #28a745 0%, #20c997 100%)';
    } else if (stats.completionRate >= 50) {
        completionProgress.style.background = 'linear-gradient(90deg, #ffc107 0%, #ff9800 100%)';
    } else {
        completionProgress.style.background = 'linear-gradient(90deg, #dc3545 0%, #c82333 100%)';
    }
    
    // 显示各餐的完成情况
    displayMealHistory('breakfast', plan.breakfast || [], intakeRecords, stats.breakfast);
    displayMealHistory('lunch', plan.lunch || [], intakeRecords, stats.lunch);
    displayMealHistory('dinner', plan.dinner || [], intakeRecords, stats.dinner);
    
    // 显示额外摄入记录
    displayManualIntake(intakeRecords);
}

// 计算完成统计
function calculateCompletionStats(plan, intakeRecords) {
    const stats = {
        breakfast: { total: 0, consumed: 0, rate: 0 },
        lunch: { total: 0, consumed: 0, rate: 0 },
        dinner: { total: 0, consumed: 0, rate: 0 },
        completionRate: 0
    };
    
    // 创建摄入记录映射
    const intakeMap = {};
    intakeRecords.forEach(record => {
        if (record.plan_item_id) {
            intakeMap[record.plan_item_id] = true;
        }
    });
    
    // 计算各餐完成情况
    ['breakfast', 'lunch', 'dinner'].forEach(mealTime => {
        const items = plan[mealTime] || [];
        stats[mealTime].total = items.length;
        stats[mealTime].consumed = items.filter(item => intakeMap[item.id]).length;
        stats[mealTime].rate = items.length > 0 
            ? Math.round((stats[mealTime].consumed / stats[mealTime].total) * 100)
            : 0;
    });
    
    // 计算总完成率
    const totalItems = stats.breakfast.total + stats.lunch.total + stats.dinner.total;
    const totalConsumed = stats.breakfast.consumed + stats.lunch.consumed + stats.dinner.consumed;
    stats.completionRate = totalItems > 0 
        ? Math.round((totalConsumed / totalItems) * 100)
        : 0;
    
    return stats;
}

// 显示单餐历史记录
function displayMealHistory(mealTime, items, intakeRecords, stats) {
    const container = document.getElementById(`history${capitalize(mealTime)}`);
    const completionEl = document.getElementById(`${mealTime}Completion`);
    
    // 创建摄入记录映射
    const intakeMap = {};
    intakeRecords.forEach(record => {
        if (record.plan_item_id) {
            intakeMap[record.plan_item_id] = record;
        }
    });
    
    // 显示完成状态
    if (stats.rate >= 80) {
        completionEl.textContent = `已完成 ${stats.consumed}/${stats.total}`;
        completionEl.className = 'meal-completion completed';
    } else if (stats.rate > 0) {
        completionEl.textContent = `部分完成 ${stats.consumed}/${stats.total}`;
        completionEl.className = 'meal-completion partial';
    } else {
        completionEl.textContent = `未完成 ${stats.consumed}/${stats.total}`;
        completionEl.className = 'meal-completion none';
    }
    
    // 显示水果卡片
    if (items.length === 0) {
        container.innerHTML = '<p style="color: #999; text-align: center; padding: 20px;">该餐没有计划</p>';
        return;
    }
    
    container.innerHTML = items.map(item => {
        const isConsumed = intakeMap[item.id];
        const consumedClass = isConsumed ? 'consumed' : 'not-consumed';
        const badge = isConsumed ? '✓' : '✕';
        
        return `
            <div class="history-fruit-card ${consumedClass}">
                <div class="consumed-badge">${badge}</div>
                <div class="fruit-name">${item.fruit_name}</div>
                <div class="fruit-amount">📊 ${item.amount}</div>
                <div class="fruit-time">⏰ ${item.recommended_time || '随时'}</div>
                ${item.nutrition_info ? `<div class="fruit-nutrition" style="font-size: 12px; color: #666; margin-top: 5px;">💊 ${item.nutrition_info}</div>` : ''}
            </div>
        `;
    }).join('');
}

// 显示额外摄入记录
function displayManualIntake(intakeRecords) {
    const section = document.getElementById('manualIntakeSection');
    const container = document.getElementById('manualIntakeList');
    
    // 筛选手动添加的记录
    const manualRecords = intakeRecords.filter(record => record.is_manual);
    
    if (manualRecords.length === 0) {
        section.style.display = 'none';
        return;
    }
    
    section.style.display = 'block';
    container.innerHTML = manualRecords.map(record => `
        <div class="manual-intake-item">
            <div class="intake-info">
                <div class="intake-name">🍎 ${record.fruit_name}</div>
                <div class="intake-details">📊 ${record.amount || '未记录数量'}</div>
                <div class="intake-time">⏰ ${formatDateTime(record.consumed_at)}</div>
            </div>
        </div>
    `).join('');
}

// 辅助函数：格式化日期 (YYYY-MM-DD)
function formatDate(date) {
    const year = date.getFullYear();
    const month = String(date.getMonth() + 1).padStart(2, '0');
    const day = String(date.getDate()).padStart(2, '0');
    return `${year}-${month}-${day}`;
}

// 辅助函数：格式化日期为中文
function formatDateChinese(dateStr) {
    const date = new Date(dateStr);
    const year = date.getFullYear();
    const month = date.getMonth() + 1;
    const day = date.getDate();
    const weekdays = ['日', '一', '二', '三', '四', '五', '六'];
    const weekday = weekdays[date.getDay()];
    return `${year}年${month}月${day}日 星期${weekday}`;
}

// 辅助函数：格式化日期时间
function formatDateTime(dateTimeStr) {
    const date = new Date(dateTimeStr);
    const hours = String(date.getHours()).padStart(2, '0');
    const minutes = String(date.getMinutes()).padStart(2, '0');
    return `${formatDate(date)} ${hours}:${minutes}`;
}

// 辅助函数：首字母大写
function capitalize(str) {
    return str.charAt(0).toUpperCase() + str.slice(1);
}


// ==================== 饮食计划功能 ====================

// 检查并加载今日计划（如果没有则自动生成）
async function checkAndLoadTodayPlan(retryCount = 0) {
    if (!currentPatient) {
        await showWarning('请先选择病人');
        return;
    }
    
    const MAX_RETRIES = 2; // 最大重试次数
    
    try {
        // 显示加载状态
        const todayPlan = document.getElementById('todayPlan');
        todayPlan.innerHTML = '<div class="loading">检查今日计划...</div>';
        
        // 获取今日计划
        const response = await fetch(`${API_BASE}/diet-plan/today?patient_id=${currentPatient.id}`);
        const data = await response.json();
        
        if (!data.success) {
            throw new Error(data.error || '获取今日计划失败');
        }
        
        // 检查是否有计划
        const hasPlan = data.plan && (data.plan.breakfast || data.plan.lunch || data.plan.dinner);
        
        if (!hasPlan) {
            // 没有计划，自动生成
            console.log('未找到今日计划，开始自动生成...');
            todayPlan.innerHTML = '<div class="loading">正在自动生成今日计划...</div>';
            
            try {
                const generateResponse = await fetch(`${API_BASE}/diet-plan/generate`, {
                    method: 'POST',
                    headers: {
                        'Content-Type': 'application/json'
                    },
                    body: JSON.stringify({
                        patient_id: currentPatient.id,
                        date: formatDate(new Date())
                    })
                });
                
                const generateData = await generateResponse.json();
                
                if (!generateData.success) {
                    throw new Error(generateData.error || '自动生成计划失败');
                }
                
                console.log('今日计划自动生成成功');
                
                // 重新加载计划
                await loadTodayPlan();
                
            } catch (generateError) {
                console.error('自动生成计划失败:', generateError);
                
                // 如果还有重试次数，则重试
                if (retryCount < MAX_RETRIES) {
                    console.log(`生成失败，正在重试 (${retryCount + 1}/${MAX_RETRIES})...`);
                    await new Promise(resolve => setTimeout(resolve, 1000)); // 等待1秒后重试
                    await checkAndLoadTodayPlan(retryCount + 1);
                } else {
                    // 重试次数用尽，使用上一次成功的计划模板
                    console.log('重试次数用尽，尝试使用历史计划模板...');
                    await useLastSuccessfulPlan();
                }
            }
        } else {
            // 有计划，直接显示
            displayTodayPlan(data.plan);
        }
        
    } catch (error) {
        console.error('检查今日计划失败:', error);
        
        // 如果还有重试次数，则重试
        if (retryCount < MAX_RETRIES) {
            console.log(`检查失败，正在重试 (${retryCount + 1}/${MAX_RETRIES})...`);
            await new Promise(resolve => setTimeout(resolve, 1000)); // 等待1秒后重试
            await checkAndLoadTodayPlan(retryCount + 1);
        } else {
            // 重试次数用尽，显示错误
            await showError('加载今日计划失败，请稍后重试或手动生成计划');
            showEmptyPlan();
        }
    }
}

// 使用上一次成功的计划模板
async function useLastSuccessfulPlan() {
    if (!currentPatient) {
        showEmptyPlan();
        return;
    }
    
    try {
        // 获取最近7天的历史计划
        const response = await fetch(`${API_BASE}/diet-plan/history?patient_id=${currentPatient.id}&days=7`);
        const data = await response.json();
        
        if (!data.success || !data.plans || data.plans.length === 0) {
            throw new Error('没有可用的历史计划');
        }
        
        // 找到最近一次有完整计划的记录
        const lastPlan = data.plans.find(p => p.breakfast || p.lunch || p.dinner);
        
        if (!lastPlan) {
            throw new Error('没有可用的历史计划模板');
        }
        
        console.log('使用历史计划模板:', lastPlan.date);
        
        // 使用历史计划作为模板生成今日计划
        const generateResponse = await fetch(`${API_BASE}/diet-plan/generate`, {
            method: 'POST',
            headers: {
                'Content-Type': 'application/json'
            },
            body: JSON.stringify({
                patient_id: currentPatient.id,
                date: formatDate(new Date()),
                template_date: lastPlan.date // 使用历史计划作为模板
            })
        });
        
        const generateData = await generateResponse.json();
        
        if (generateData.success) {
            console.log('基于历史模板生成计划成功');
            await loadTodayPlan();
        } else {
            throw new Error('基于模板生成失败');
        }
        
    } catch (error) {
        console.error('使用历史计划模板失败:', error);
        await showWarning('自动生成计划失败，请手动生成今日计划');
        showEmptyPlan();
    }
}

// 加载今日计划
async function loadTodayPlan() {
    if (!currentPatient) {
        await showWarning('请先选择病人');
        return;
    }
    
    try {
        // 尝试从缓存加载
        const today = formatDate(new Date());
        const cacheKey = `${CACHE_KEYS.TODAY_PLAN}_${today}`;
        const cachedPlan = CacheManager.get(
            cacheKey, 
            currentPatient.id, 
            CACHE_EXPIRY.TODAY_PLAN
        );
        
        if (cachedPlan) {
            console.log('从缓存加载今日计划');
            displayTodayPlan(cachedPlan);
            return;
        }
        
        // 缓存未命中，从API加载
        console.log('从API加载今日计划');
        
        // 显示加载状态
        const todayPlan = document.getElementById('todayPlan');
        todayPlan.innerHTML = '<div class="loading">加载中...</div>';
        
        // 获取今日计划
        const response = await fetch(`${API_BASE}/diet-plan/today?patient_id=${currentPatient.id}`);
        const data = await response.json();
        
        if (!data.success) {
            throw new Error(data.error || '获取今日计划失败');
        }
        
        if (!data.plan || (!data.plan.breakfast && !data.plan.lunch && !data.plan.dinner)) {
            // 没有计划，显示空状态
            showEmptyPlan();
            return;
        }
        
        // 保存到缓存
        CacheManager.set(cacheKey, data.plan, currentPatient.id);
        
        // 显示计划
        displayTodayPlan(data.plan);
        
    } catch (error) {
        console.error('加载今日计划失败:', error);
        await showError('加载今日计划失败: ' + error.message);
        showEmptyPlan();
    }
}

// 显示空计划状态
function showEmptyPlan() {
    const todayPlan = document.getElementById('todayPlan');
    todayPlan.innerHTML = `
        <div class="plan-empty">
            <div class="empty-icon">📋</div>
            <p>暂无今日饮食计划</p>
            <p class="empty-hint">点击"生成今日计划"按钮开始</p>
        </div>
    `;
    
    // 隐藏所有餐段
    document.getElementById('breakfastSection').style.display = 'none';
    document.getElementById('lunchSection').style.display = 'none';
    document.getElementById('dinnerSection').style.display = 'none';
}

// 显示今日计划
function displayTodayPlan(plan) {
    // 隐藏空状态
    const todayPlan = document.getElementById('todayPlan');
    todayPlan.innerHTML = '';
    
    // 显示各餐计划
    displayMealPlan('breakfast', plan.breakfast || []);
    displayMealPlan('lunch', plan.lunch || []);
    displayMealPlan('dinner', plan.dinner || []);
}

// 显示单餐计划
function displayMealPlan(mealTime, items) {
    const section = document.getElementById(`${mealTime}Section`);
    const container = document.getElementById(`${mealTime}Fruits`);
    const statusEl = document.getElementById(`${mealTime}Status`);
    
    if (items.length === 0) {
        section.style.display = 'none';
        return;
    }
    
    section.style.display = 'block';
    
    // 计算完成状态
    const consumed = items.filter(item => item.consumed).length;
    const total = items.length;
    const rate = total > 0 ? Math.round((consumed / total) * 100) : 0;
    
    // 更新状态显示
    if (rate === 100) {
        statusEl.textContent = '✓ 已完成';
        statusEl.className = 'meal-status completed';
    } else if (rate > 0) {
        statusEl.textContent = `${consumed}/${total} 已完成`;
        statusEl.className = 'meal-status partial';
    } else {
        statusEl.textContent = '未完成';
        statusEl.className = 'meal-status pending';
    }
    
    // 显示水果卡片
    container.innerHTML = items.map(item => {
        const consumedClass = item.consumed ? 'consumed' : '';
        const badge = item.consumed ? '✓' : '';
        
        return `
            <div class="diet-fruit-card ${consumedClass}" data-item-id="${item.id}">
                ${item.consumed ? '<div class="consumed-badge">✓</div>' : ''}
                <div class="fruit-name">${item.fruit_name}</div>
                <div class="fruit-amount">📊 ${item.amount}</div>
                <div class="fruit-time">⏰ ${item.recommended_time || '随时'}</div>
                ${item.nutrition_info ? `<div class="fruit-nutrition">${item.nutrition_info}</div>` : ''}
                ${item.notes ? `<div class="fruit-notes">💡 ${item.notes}</div>` : ''}
                <button class="mark-consumed-btn ${item.consumed ? 'consumed' : ''}" 
                        onclick="toggleConsumed(${item.id}, ${item.consumed ? 'true' : 'false'})">
                    ${item.consumed ? '取消标记' : '标记已食用'}
                </button>
            </div>
        `;
    }).join('');
}

// 生成今日计划
async function generatePlan() {
    if (!currentPatient) {
        await showWarning('请先选择病人');
        return;
    }
    
    // 确认是否生成
    const confirmed = await showConfirm('确定要生成今日饮食计划吗？');
    if (!confirmed) {
        return;
    }
    
    try {
        // 显示加载状态
        const todayPlan = document.getElementById('todayPlan');
        todayPlan.innerHTML = '<div class="loading">正在生成计划，请稍候...</div>';
        
        // 调用API生成计划
        const response = await fetch(`${API_BASE}/diet-plan/generate`, {
            method: 'POST',
            headers: {
                'Content-Type': 'application/json'
            },
            body: JSON.stringify({
                patient_id: currentPatient.id,
                date: formatDate(new Date())
            })
        });
        
        const data = await response.json();
        
        if (!data.success) {
            throw new Error(data.error || '生成计划失败');
        }
        
        // 清除今日计划缓存（因为生成了新计划）
        const today = formatDate(new Date());
        const cacheKey = `${CACHE_KEYS.TODAY_PLAN}_${today}`;
        CacheManager.remove(cacheKey, currentPatient.id);
        console.log('今日计划缓存已清除');
        
        await showSuccess('今日饮食计划已生成！');
        
        // 重新加载计划
        await loadTodayPlan();
        
    } catch (error) {
        console.error('生成计划失败:', error);
        await showError('生成计划失败: ' + error.message);
        showEmptyPlan();
    }
}

// 切换已食用状态
async function toggleConsumed(planItemId, isCurrentlyConsumed) {
    if (!currentPatient) {
        await showWarning('请先选择病人');
        return;
    }
    
    // 调试日志
    console.log('toggleConsumed 调用:', {
        planItemId: planItemId,
        isCurrentlyConsumed: isCurrentlyConsumed,
        patient_id: currentPatient.id
    });
    
    // 验证 planItemId
    if (!planItemId || planItemId === 'undefined' || planItemId === 'null') {
        console.error('planItemId 无效:', planItemId);
        await showError('操作失败: 计划项ID无效，请刷新页面重试');
        return;
    }
    
    try {
        if (isCurrentlyConsumed) {
            // 取消标记
            // 首先需要找到对应的摄入记录ID
            const intakeResponse = await fetch(`${API_BASE}/intake/daily?patient_id=${currentPatient.id}&date=${formatDate(new Date())}`);
            const intakeData = await intakeResponse.json();
            
            if (!intakeData.success) {
                throw new Error('获取摄入记录失败');
            }
            
            // 找到对应的记录
            const record = intakeData.records.find(r => r.plan_item_id === planItemId);
            if (!record) {
                throw new Error('未找到摄入记录');
            }
            
            // 删除记录
            const response = await fetch(`${API_BASE}/intake/${record.id}?patient_id=${currentPatient.id}`, {
                method: 'DELETE'
            });
            
            const data = await response.json();
            
            if (!data.success) {
                throw new Error(data.error || '取消标记失败');
            }
            
            await showSuccess('已取消标记');
        } else {
            // 标记为已食用
            console.log('发送标记请求:', {
                patient_id: currentPatient.id,
                plan_item_id: planItemId
            });
            
            const response = await fetch(`${API_BASE}/intake/mark`, {
                method: 'POST',
                headers: {
                    'Content-Type': 'application/json'
                },
                body: JSON.stringify({
                    patient_id: currentPatient.id,
                    plan_item_id: planItemId
                })
            });
            
            const data = await response.json();
            
            console.log('标记响应:', data);
            
            if (!data.success) {
                throw new Error(data.error || '标记失败');
            }
            
            await showSuccess('已标记为已食用');
        }
        
        // 清除今日计划缓存（因为状态已改变）
        const today = formatDate(new Date());
        const cacheKey = `${CACHE_KEYS.TODAY_PLAN}_${today}`;
        CacheManager.remove(cacheKey, currentPatient.id);
        console.log('今日计划缓存已清除');
        
        // 重新加载计划以更新状态
        await loadTodayPlan();
        
    } catch (error) {
        console.error('操作失败:', error);
        await showError('操作失败: ' + error.message);
    }
}

// 标记为已食用（简化版本，供外部调用）
async function markAsConsumed(planItemId) {
    await toggleConsumed(planItemId, false);
}

// 手动添加摄入记录
async function addManualIntake() {
    if (!currentPatient) {
        await showWarning('请先选择病人');
        return;
    }
    
    // 使用自定义弹窗获取输入
    const fruitName = prompt('请输入水果名称：');
    if (!fruitName || !fruitName.trim()) {
        return;
    }
    
    const amount = prompt('请输入食用量（例如：1个、100克）：');
    if (!amount || !amount.trim()) {
        return;
    }
    
    try {
        // 调用API添加记录
        const response = await fetch(`${API_BASE}/intake/manual`, {
            method: 'POST',
            headers: {
                'Content-Type': 'application/json'
            },
            body: JSON.stringify({
                patient_id: currentPatient.id,
                fruit_name: fruitName.trim(),
                amount: amount.trim()
            })
        });
        
        const data = await response.json();
        
        if (!data.success) {
            throw new Error(data.error || '添加失败');
        }
        
        await showSuccess(`已添加摄入记录：${fruitName} ${amount}`);
        
        // 如果有安全警告，显示
        if (data.safety_warning) {
            await showWarning(data.safety_warning);
        }
        
    } catch (error) {
        console.error('添加摄入记录失败:', error);
        await showError('添加摄入记录失败: ' + error.message);
    }
}

// 初始化饮食计划功能
function initDietPlanFeature() {
    // 生成今日计划按钮
    const generateBtn = document.getElementById('generatePlanBtn');
    if (generateBtn) {
        generateBtn.addEventListener('click', generatePlan);
    }
    
    // 重新生成按钮
    const refreshBtn = document.getElementById('refreshPlanBtn');
    if (refreshBtn) {
        refreshBtn.addEventListener('click', async () => {
            const confirmed = await showConfirm('确定要重新生成今日计划吗？\n这将替换当前的计划。');
            if (confirmed) {
                await generatePlan();
            }
        });
    }
    
    console.log('饮食计划功能已初始化');
}

// ==================== 浏览器通知功能 ====================

// 提醒检查定时器
let reminderCheckInterval = null;

// 发送浏览器通知
function sendNotification(title, body, options = {}) {
    // 检查浏览器是否支持通知
    if (!('Notification' in window)) {
        console.warn('浏览器不支持通知功能');
        // 降级到页面内提醒
        showPageNotification(title, body);
        return null;
    }
    
    // 检查通知权限
    if (Notification.permission !== 'granted') {
        console.warn('通知权限未授权');
        // 降级到页面内提醒
        showPageNotification(title, body);
        return null;
    }
    
    try {
        // 合并默认选项
        const notificationOptions = {
            body: body,
            icon: options.icon || '/images/fruit-icon.png',
            badge: options.badge || '/images/badge.png',
            tag: options.tag || 'diet-reminder',
            requireInteraction: options.requireInteraction !== undefined ? options.requireInteraction : true,
            silent: options.silent || false,
            ...options
        };
        
        // 创建通知
        const notification = new Notification(title, notificationOptions);
        
        // 通知点击事件
        notification.onclick = function(event) {
            event.preventDefault();
            
            // 聚焦窗口
            window.focus();
            
            // 切换到饮食计划标签页
            switchTab('dietPlan');
            
            // 关闭通知
            notification.close();
            
            console.log('通知被点击，已切换到饮食计划页面');
        };
        
        // 通知关闭事件
        notification.onclose = function() {
            console.log('通知已关闭');
        };
        
        // 通知错误事件
        notification.onerror = function(error) {
            console.error('通知发送失败:', error);
        };
        
        // 播放提示音（可选）
        if (!options.silent) {
            playNotificationSound();
        }
        
        console.log('通知已发送:', title);
        return notification;
        
    } catch (error) {
        console.error('发送通知失败:', error);
        // 降级到页面内提醒
        showPageNotification(title, body);
        return null;
    }
}

// 页面内提醒（降级方案）
function showPageNotification(title, body) {
    // 创建页面内通知元素
    const notification = document.createElement('div');
    notification.className = 'page-notification';
    notification.innerHTML = `
        <div class="page-notification-content">
            <div class="page-notification-icon">🔔</div>
            <div class="page-notification-text">
                <div class="page-notification-title">${title}</div>
                <div class="page-notification-body">${body}</div>
            </div>
            <button class="page-notification-close" onclick="this.parentElement.parentElement.remove()">✕</button>
        </div>
    `;
    
    // 添加到页面
    document.body.appendChild(notification);
    
    // 播放提示音
    playNotificationSound();
    
    // 5秒后自动关闭
    setTimeout(() => {
        if (notification.parentElement) {
            notification.remove();
        }
    }, 5000);
    
    console.log('页面内通知已显示:', title);
}

// 播放通知提示音
function playNotificationSound() {
    try {
        // 创建简单的提示音（使用Web Audio API）
        const audioContext = new (window.AudioContext || window.webkitAudioContext)();
        const oscillator = audioContext.createOscillator();
        const gainNode = audioContext.createGain();
        
        oscillator.connect(gainNode);
        gainNode.connect(audioContext.destination);
        
        // 设置音调和音量
        oscillator.frequency.value = 800; // 频率 800Hz
        gainNode.gain.value = 0.1; // 音量 10%
        
        // 播放 200ms
        oscillator.start(audioContext.currentTime);
        oscillator.stop(audioContext.currentTime + 0.2);
        
        console.log('提示音已播放');
    } catch (error) {
        console.error('播放提示音失败:', error);
    }
}

// 定时检查提醒
async function checkReminders() {
    // 如果没有选中病人，不检查
    if (!currentPatient) {
        return;
    }
    
    try {
        // 获取当前时间
        const now = new Date();
        const currentTime = `${String(now.getHours()).padStart(2, '0')}:${String(now.getMinutes()).padStart(2, '0')}`;
        
        console.log('检查提醒时间:', currentTime);
        
        // 获取提醒设置
        const response = await fetch(`${API_BASE}/reminders?patient_id=${currentPatient.id}`);
        const data = await response.json();
        
        if (!data.success || !data.reminders) {
            console.log('未获取到提醒设置');
            return;
        }
        
        // 检查每个提醒
        for (const reminder of data.reminders) {
            // 只检查启用的提醒
            if (!reminder.enabled) {
                continue;
            }
            
            // 提取时间（HH:MM格式）
            const reminderTime = reminder.reminder_time.substring(0, 5);
            
            // 检查是否到达提醒时间
            if (reminderTime === currentTime) {
                console.log('到达提醒时间:', reminder.meal_time, reminderTime);
                
                // 检查今天是否已经发送过这个提醒
                const storageKey = `reminder_sent_${currentPatient.id}_${reminder.meal_time}_${formatDate(now)}`;
                const alreadySent = localStorage.getItem(storageKey);
                
                if (alreadySent) {
                    console.log('今天已发送过此提醒，跳过');
                    continue;
                }
                
                // 获取提醒内容
                const contentResponse = await fetch(`${API_BASE}/reminders/content/${reminder.meal_time}?patient_id=${currentPatient.id}`);
                const contentData = await contentResponse.json();
                
                if (contentData.success && contentData.content) {
                    // 发送通知
                    const mealTimeNames = {
                        breakfast: '早餐',
                        lunch: '午餐',
                        dinner: '晚餐'
                    };
                    
                    const title = `🍎 ${mealTimeNames[reminder.meal_time]}水果提醒`;
                    const body = contentData.content.message || '该吃水果啦！';
                    
                    sendNotification(title, body, {
                        tag: `reminder-${reminder.meal_time}`,
                        requireInteraction: true
                    });
                    
                    // 标记为已发送
                    localStorage.setItem(storageKey, 'true');
                    
                    console.log('提醒已发送:', reminder.meal_time);
                } else {
                    console.error('获取提醒内容失败:', contentData.error);
                }
            }
        }
        
    } catch (error) {
        console.error('检查提醒失败:', error);
    }
}

// 启动提醒检查
function startReminderCheck() {
    // 如果已经在运行，先停止
    if (reminderCheckInterval) {
        stopReminderCheck();
    }
    
    console.log('启动提醒检查...');
    
    // 立即检查一次
    checkReminders();
    
    // 每分钟检查一次
    reminderCheckInterval = setInterval(checkReminders, 60000);
    
    console.log('提醒检查已启动，每分钟检查一次');
}

// 停止提醒检查
function stopReminderCheck() {
    if (reminderCheckInterval) {
        clearInterval(reminderCheckInterval);
        reminderCheckInterval = null;
        console.log('提醒检查已停止');
    }
}

// 清理过期的提醒记录（每天清理一次）
function cleanupOldReminderRecords() {
    try {
        const today = formatDate(new Date());
        const keysToRemove = [];
        
        // 遍历localStorage查找过期的提醒记录
        for (let i = 0; i < localStorage.length; i++) {
            const key = localStorage.key(i);
            if (key && key.startsWith('reminder_sent_')) {
                // 提取日期部分
                const parts = key.split('_');
                const date = parts[parts.length - 1];
                
                // 如果不是今天的记录，标记为删除
                if (date !== today) {
                    keysToRemove.push(key);
                }
            }
        }
        
        // 删除过期记录
        keysToRemove.forEach(key => {
            localStorage.removeItem(key);
        });
        
        if (keysToRemove.length > 0) {
            console.log(`已清理 ${keysToRemove.length} 条过期提醒记录`);
        }
    } catch (error) {
        console.error('清理过期提醒记录失败:', error);
    }
}


// ==================== 统计报告功能 ====================

// 全局变量存储图表实例
let completionChart = null;
let nutritionChart = null;
let currentStatisticsPeriod = 7; // 默认7天

// 初始化统计功能
function initStatisticsFeature() {
    // 加载统计按钮
    const loadStatisticsBtn = document.getElementById('loadStatisticsBtn');
    if (loadStatisticsBtn) {
        loadStatisticsBtn.addEventListener('click', loadStatistics);
    }
    
    // 统计周期选择按钮
    const periodBtns = document.querySelectorAll('.period-btn');
    periodBtns.forEach(btn => {
        btn.addEventListener('click', () => {
            // 移除所有按钮的active类
            periodBtns.forEach(b => b.classList.remove('active'));
            // 添加active类到当前按钮
            btn.classList.add('active');
            
            // 更新当前周期
            currentStatisticsPeriod = parseInt(btn.dataset.days);
            
            // 如果已经加载过统计，自动刷新
            const statisticsDetails = document.getElementById('statisticsDetails');
            if (statisticsDetails.style.display !== 'none') {
                loadStatistics();
            }
        });
    });
    
    // 设置默认选中7天
    const defaultBtn = document.querySelector('.period-btn[data-days="7"]');
    if (defaultBtn) {
        defaultBtn.classList.add('active');
    }
    
    console.log('统计报告功能已初始化');
}

// 加载统计数据
async function loadStatistics() {
    if (!currentPatient) {
        await showWarning('请先选择病人');
        return;
    }
    
    try {
        // 显示加载状态
        const statisticsContent = document.getElementById('statisticsContent');
        const statisticsDetails = document.getElementById('statisticsDetails');
        
        statisticsContent.innerHTML = '<div class="loading">正在生成统计报告...</div>';
        statisticsContent.style.display = 'block';
        statisticsDetails.style.display = 'none';
        
        // 获取统计数据
        const response = await fetch(`${API_BASE}/statistics/report?patient_id=${currentPatient.id}&days=${currentStatisticsPeriod}`);
        const data = await response.json();
        
        if (!data.success) {
            throw new Error(data.error || '获取统计数据失败');
        }
        
        console.log('统计数据:', data); // 调试日志
        
        // 检查数据结构并转换
        const statistics = data.statistics || {};
        const history = data.history || [];
        
        // 准备每日完成率数据（用于图表）
        const daily_completion = history.map(day => ({
            date: day.date,
            rate: day.completion_rate || 0
        }));
        
        const report = {
            total_days: statistics.total_days || 0,
            completion_rate: statistics.overall_completion_rate || 0,
            completed_days: statistics.total_completed || 0,
            total_planned: statistics.total_planned || 0,
            top_fruits: data.top_fruits || [],
            nutrition_summary: data.nutrition || {},
            history: history,
            daily_completion: daily_completion
        };
        
        // 检查数据是否充足
        if (report.total_days < 3) {
            showInsufficientDataWarning(report.total_days);
            return;
        }
        
        // 隐藏空状态，显示详情
        statisticsContent.style.display = 'none';
        statisticsDetails.style.display = 'block';
        
        // 隐藏数据不足警告
        document.getElementById('insufficientDataWarning').style.display = 'none';
        
        // 显示统计数据
        displayCompletionRate(report);
        displayTopFruits(report.top_fruits);
        displayNutritionSummary(report.nutrition_summary);
        displayDietSuggestions(report);
        
        console.log('统计报告加载成功');
        
    } catch (error) {
        console.error('加载统计数据失败:', error);
        await showError('加载统计数据失败: ' + error.message);
        
        // 显示空状态
        const statisticsContent = document.getElementById('statisticsContent');
        statisticsContent.innerHTML = `
            <div class="statistics-empty">
                <div class="empty-icon">📊</div>
                <p>加载失败，请重试</p>
            </div>
        `;
        statisticsContent.style.display = 'block';
        document.getElementById('statisticsDetails').style.display = 'none';
    }
}

// 显示数据不足警告
function showInsufficientDataWarning(totalDays) {
    const statisticsContent = document.getElementById('statisticsContent');
    const statisticsDetails = document.getElementById('statisticsDetails');
    const warningBox = document.getElementById('insufficientDataWarning');
    
    statisticsContent.style.display = 'none';
    statisticsDetails.style.display = 'block';
    warningBox.style.display = 'block';
    
    // 更新警告文本
    const warningText = warningBox.querySelector('p');
    if (warningText) {
        warningText.textContent = `当前只有 ${totalDays} 天的数据记录，建议至少积累 3 天的数据后再查看统计报告。请继续使用系统记录您的饮食情况。`;
    }
    
    // 隐藏所有统计卡片
    document.querySelectorAll('.statistics-card').forEach(card => {
        card.style.display = 'none';
    });
}

// 显示完成率统计
function displayCompletionRate(report) {
    // 显示卡片
    const card = document.querySelector('.statistics-card:nth-child(2)');
    if (card) {
        card.style.display = 'block';
    }
    
    // 更新完成率数值
    const completionRateEl = document.getElementById('overallCompletionRate');
    if (completionRateEl) {
        completionRateEl.textContent = `${report.completion_rate}%`;
    }
    
    // 更新统计周期文本
    const periodTextEl = document.getElementById('completionPeriodText');
    if (periodTextEl) {
        periodTextEl.textContent = `最近${currentStatisticsPeriod}天`;
    }
    
    // 绘制完成率图表
    drawCompletionChart(report.daily_completion);
}

// 绘制完成率图表
function drawCompletionChart(dailyCompletion) {
    const canvas = document.getElementById('completionChart');
    if (!canvas) {
        console.error('找不到完成率图表画布');
        return;
    }
    
    // 销毁旧图表
    if (completionChart) {
        completionChart.destroy();
    }
    
    // 准备数据
    const labels = dailyCompletion.map(item => {
        const date = new Date(item.date);
        return `${date.getMonth() + 1}/${date.getDate()}`;
    });
    
    const data = dailyCompletion.map(item => item.rate);
    
    // 创建图表
    const ctx = canvas.getContext('2d');
    completionChart = new Chart(ctx, {
        type: 'line',
        data: {
            labels: labels,
            datasets: [{
                label: '完成率 (%)',
                data: data,
                borderColor: 'rgb(75, 192, 192)',
                backgroundColor: 'rgba(75, 192, 192, 0.1)',
                tension: 0.3,
                fill: true,
                pointRadius: 4,
                pointHoverRadius: 6,
                pointBackgroundColor: 'rgb(75, 192, 192)',
                pointBorderColor: '#fff',
                pointBorderWidth: 2
            }]
        },
        options: {
            responsive: true,
            maintainAspectRatio: false,
            plugins: {
                legend: {
                    display: false
                },
                tooltip: {
                    callbacks: {
                        label: function(context) {
                            return `完成率: ${context.parsed.y}%`;
                        }
                    }
                }
            },
            scales: {
                y: {
                    beginAtZero: true,
                    max: 100,
                    ticks: {
                        callback: function(value) {
                            return value + '%';
                        }
                    },
                    grid: {
                        color: 'rgba(0, 0, 0, 0.05)'
                    }
                },
                x: {
                    grid: {
                        display: false
                    }
                }
            }
        }
    });
    
    console.log('完成率图表已绘制');
}

// 显示常吃水果排行榜
function displayTopFruits(topFruits) {
    // 显示卡片
    const card = document.querySelector('.statistics-card:nth-child(3)');
    if (card) {
        card.style.display = 'block';
    }
    
    const container = document.getElementById('topFruitsList');
    if (!container) {
        console.error('找不到常吃水果列表容器');
        return;
    }
    
    if (!topFruits || topFruits.length === 0) {
        container.innerHTML = '<p style="text-align: center; color: #999; padding: 20px;">暂无数据</p>';
        return;
    }
    
    // 生成排行榜HTML
    container.innerHTML = topFruits.map((fruit, index) => {
        // 奖牌图标
        const medals = ['🥇', '🥈', '🥉'];
        const medal = index < 3 ? medals[index] : `${index + 1}.`;
        
        // 计算进度条宽度（相对于第一名）
        const maxCount = topFruits[0].count;
        const percentage = Math.round((fruit.count / maxCount) * 100);
        
        return `
            <div class="top-fruit-item">
                <div class="fruit-rank">${medal}</div>
                <div class="fruit-info">
                    <div class="fruit-name-row">
                        <span class="fruit-name">${fruit.fruit_name}</span>
                        <span class="fruit-count">${fruit.count}次</span>
                    </div>
                    <div class="fruit-progress">
                        <div class="fruit-progress-bar" style="width: ${percentage}%"></div>
                    </div>
                </div>
            </div>
        `;
    }).join('');
    
    console.log('常吃水果排行榜已显示');
}

// 显示营养摄入汇总
function displayNutritionSummary(nutritionSummary) {
    // 显示卡片
    const card = document.querySelector('.statistics-card:nth-child(4)');
    if (card) {
        card.style.display = 'block';
    }
    
    if (!nutritionSummary || Object.keys(nutritionSummary).length === 0) {
        // 如果没有营养数据，显示提示
        const chartCanvas = document.getElementById('nutritionChart');
        if (chartCanvas) {
            const parent = chartCanvas.parentElement;
            parent.innerHTML = '<p style="text-align: center; color: #999; padding: 40px;">暂无营养数据</p>';
        }
        return;
    }
    
    // 转换营养数据为图表格式
    const chartData = {
        '总摄入次数': nutritionSummary.total_intake || 0,
        '水果种类': nutritionSummary.fruit_variety || 0,
        '日均摄入': parseFloat((nutritionSummary.avg_daily_intake || 0).toFixed(1))
    };
    
    // 绘制营养摄入图表
    drawNutritionChart(chartData);
    
    // 显示营养汇总表格
    displayNutritionTable(nutritionSummary);
}

// 绘制营养摄入图表
function drawNutritionChart(nutritionSummary) {
    const canvas = document.getElementById('nutritionChart');
    if (!canvas) {
        console.error('找不到营养图表画布');
        return;
    }
    
    // 销毁旧图表
    if (nutritionChart) {
        nutritionChart.destroy();
    }
    
    // 准备数据
    const nutrients = Object.keys(nutritionSummary);
    const values = Object.values(nutritionSummary);
    
    // 如果没有数据，不绘制图表
    if (nutrients.length === 0) {
        return;
    }
    
    // 创建图表
    const ctx = canvas.getContext('2d');
    nutritionChart = new Chart(ctx, {
        type: 'bar',
        data: {
            labels: nutrients,
            datasets: [{
                label: '摄入量',
                data: values,
                backgroundColor: [
                    'rgba(255, 99, 132, 0.7)',
                    'rgba(54, 162, 235, 0.7)',
                    'rgba(255, 206, 86, 0.7)',
                    'rgba(75, 192, 192, 0.7)',
                    'rgba(153, 102, 255, 0.7)',
                    'rgba(255, 159, 64, 0.7)'
                ],
                borderColor: [
                    'rgba(255, 99, 132, 1)',
                    'rgba(54, 162, 235, 1)',
                    'rgba(255, 206, 86, 1)',
                    'rgba(75, 192, 192, 1)',
                    'rgba(153, 102, 255, 1)',
                    'rgba(255, 159, 64, 1)'
                ],
                borderWidth: 2,
                borderRadius: 6
            }]
        },
        options: {
            responsive: true,
            maintainAspectRatio: false,
            plugins: {
                legend: {
                    display: false
                },
                tooltip: {
                    callbacks: {
                        label: function(context) {
                            return `${context.label}: ${context.parsed.y}`;
                        }
                    }
                }
            },
            scales: {
                y: {
                    beginAtZero: true,
                    grid: {
                        color: 'rgba(0, 0, 0, 0.05)'
                    }
                },
                x: {
                    grid: {
                        display: false
                    }
                }
            }
        }
    });
    
    console.log('营养摄入图表已绘制');
}

// 显示营养汇总表格
function displayNutritionTable(nutritionSummary) {
    const tableBody = document.getElementById('nutritionTableBody');
    if (!tableBody) {
        console.error('找不到营养表格容器');
        return;
    }
    
    // 准备表格数据
    const tableData = [
        { label: '总摄入次数', value: nutritionSummary.total_intake || 0, unit: '次' },
        { label: '水果种类', value: nutritionSummary.fruit_variety || 0, unit: '种' },
        { label: '日均摄入', value: (nutritionSummary.avg_daily_intake || 0).toFixed(1), unit: '次' },
        { label: '手动添加', value: nutritionSummary.manual_intake_count || 0, unit: '次' }
    ];
    
    // 添加按餐次统计
    if (nutritionSummary.by_meal_time) {
        const mealTimes = nutritionSummary.by_meal_time;
        if (mealTimes.breakfast) {
            tableData.push({ label: '早餐摄入', value: mealTimes.breakfast.count, unit: '次' });
        }
        if (mealTimes.lunch) {
            tableData.push({ label: '午餐摄入', value: mealTimes.lunch.count, unit: '次' });
        }
        if (mealTimes.dinner) {
            tableData.push({ label: '晚餐摄入', value: mealTimes.dinner.count, unit: '次' });
        }
    }
    
    // 生成表格行
    tableBody.innerHTML = tableData.map(item => `
        <tr>
            <td>${item.label}</td>
            <td>${item.value} ${item.unit}</td>
        </tr>
    `).join('');
    
    console.log('营养汇总表格已显示');
}

// 显示饮食建议
function displayDietSuggestions(report) {
    // 显示卡片
    const card = document.querySelector('.statistics-card:nth-child(5)');
    if (card) {
        card.style.display = 'block';
    }
    
    const container = document.getElementById('dietSuggestions');
    if (!container) {
        console.error('找不到饮食建议容器');
        return;
    }
    
    // 生成建议
    const suggestions = generateDietSuggestions(report);
    
    if (suggestions.length === 0) {
        container.innerHTML = '<p style="text-align: center; color: #999; padding: 20px;">暂无建议</p>';
        return;
    }
    
    // 显示建议列表
    container.innerHTML = suggestions.map(suggestion => `
        <div class="suggestion-item ${suggestion.type}">
            <div class="suggestion-icon">${suggestion.icon}</div>
            <div class="suggestion-text">${suggestion.text}</div>
        </div>
    `).join('');
    
    console.log('饮食建议已显示');
}

// 生成饮食建议
function generateDietSuggestions(report) {
    const suggestions = [];
    
    // 根据完成率给出建议
    if (report.completion_rate >= 80) {
        suggestions.push({
            type: 'success',
            icon: '👍',
            text: '太棒了！您的饮食计划完成率很高，请继续保持良好的饮食习惯。'
        });
    } else if (report.completion_rate >= 50) {
        suggestions.push({
            type: 'warning',
            icon: '💪',
            text: '您的饮食计划完成率还不错，但还有提升空间。建议设置提醒帮助您按时食用水果。'
        });
    } else {
        suggestions.push({
            type: 'danger',
            icon: '⚠️',
            text: '您的饮食计划完成率较低，建议您重视水果摄入，这对健康很重要。'
        });
    }
    
    // 根据水果种类给出建议
    if (report.top_fruits && report.top_fruits.length > 0) {
        const topFruit = report.top_fruits[0];
        suggestions.push({
            type: 'info',
            icon: '🍎',
            text: `您最常食用的水果是${topFruit.fruit_name}，建议适当增加水果种类，获得更均衡的营养。`
        });
    }
    
    // 根据数据天数给出建议
    if (report.total_days < 7) {
        suggestions.push({
            type: 'info',
            icon: '📅',
            text: '建议您继续记录饮食数据，积累更多数据后可以获得更准确的统计分析。'
        });
    }
    
    // 通用健康建议
    suggestions.push({
        type: 'info',
        icon: '💡',
        text: '建议每天食用多种颜色的水果，以获得不同的营养素和抗氧化物质。'
    });
    
    return suggestions;
}

// 在initEventListeners中添加统计功能初始化
// 注意：这个函数调用应该已经在initEventListeners中了，如果没有需要添加
// initStatisticsFeature();
