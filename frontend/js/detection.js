// 启动摄像头
async function startCamera() {
    try {
        videoStream = await navigator.mediaDevices.getUserMedia({ 
            video: { width: 640, height: 480 } 
        });
        
        const video = document.getElementById('video');
        video.srcObject = videoStream;
        
        document.getElementById('startCameraBtn').disabled = true;
        document.getElementById('captureBtn').disabled = false;
        document.getElementById('stopCameraBtn').disabled = false;
    } catch (error) {
        alert('无法访问摄像头: ' + error.message);
    }
}

// 停止摄像头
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

// 拍照并识别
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

// 上传图片并识别
async function uploadAndDetect(e) {
    const file = e.target.files[0];
    if (file) {
        await detectFruit(file);
    }
}
