// 全局变量
let currentPatient = null;
let videoStream = null;
const API_BASE = 'http://localhost:5000/api';

// 页面加载完成后初始化
document.addEventListener('DOMContentLoaded', () => {
    loadPatients();
    initTabs();
    initEventListeners();
});

// 加载病人列表
async function loadPatients() {
    try {
        const response = await fetch(`${API_BASE}/patients`);
        const patients = await response.json();
        
        const select = document.getElementById('patientSelect');
        patients.forEach(patient => {
            const option = document.createElement('option');
            option.value = patient.id;
            option.textContent = `${patient.name} (${patient.age}岁)`;
            select.appendChild(option);
        });
    } catch (error) {
        console.error('加载病人列表失败:', error);
    }
}

// 初始化标签页
function initTabs() {
    const tabBtns = document.querySelectorAll('.tab-btn');
    tabBtns.forEach(btn => {
        btn.addEventListener('click', () => {
            const tabName = btn.dataset.tab;
            switchTab(tabName);
        });
    });
}

// 切换标签页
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

// 初始化事件监听
function initEventListeners() {
    // 病人选择
    document.getElementById('patientSelect').addEventListener('change', onPatientChange);
    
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
    
    // 警告弹窗
    document.querySelector('.close').addEventListener('click', closeModal);
}
