// 病人选择变化
async function onPatientChange(e) {
    const patientId = parseInt(e.target.value);
    if (!patientId) {
        currentPatient = null;
        document.getElementById('patientInfo').innerHTML = '';
        return;
    }
    
    try {
        const response = await fetch(`${API_BASE}/patient/${patientId}`);
        currentPatient = await response.json();
        displayPatientInfo(currentPatient);
    } catch (error) {
        console.error('获取病人信息失败:', error);
    }
}

// 显示病人信息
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
