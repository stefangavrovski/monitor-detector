const videoFeed = document.getElementById('videoFeed');
const uploadedImage = document.getElementById('uploadedImage');
const startBtn = document.getElementById('startBtn');
const stopBtn = document.getElementById('stopBtn');
const exitBtn = document.getElementById('exitBtn');
const onMonitorsSpan = document.getElementById('onMonitors');
const offMonitorsSpan = document.getElementById('offMonitors');
const imageUpload = document.getElementById('imageUpload');
const uploadBtn = document.getElementById('uploadBtn');
const detectionOverlay = document.getElementById('detectionOverlay');
const toastContainer = document.getElementById('toastContainer');
const fileNameDisplay = document.getElementById('fileNameDisplay');

let eventSource = null;

function showToast(message, type = 'success') {
    const toast = document.createElement('div');
    toast.className = `
        fixed right-4 mb-4 px-6 py-4 rounded-lg shadow-lg 
        ${type === 'success' ? 'bg-green-500' : 'bg-red-500'} 
        text-white 
        animate-slide-in
    `;
    toast.textContent = message;
    
    toastContainer.appendChild(toast);

    setTimeout(() => {
        toast.style.animation = 'slideOut 0.5s forwards';
        setTimeout(() => {
            toastContainer.removeChild(toast);
        }, 500);
    }, 3000);
}

function updateDetectionBoxes(detections, imageWidth, imageHeight) {
    detectionOverlay.innerHTML = '';
    
    const isCamera = videoFeed.style.display === 'block';
    const displayedImage = isCamera ? videoFeed : uploadedImage;
    const imageRect = displayedImage.getBoundingClientRect();
    const overlayRect = detectionOverlay.getBoundingClientRect();

    const containerAspectRatio = overlayRect.width / overlayRect.height;
    const imageAspectRatio = imageWidth / imageHeight;
    
    let scaledWidth, scaledHeight, offsetX, offsetY;
    
    if (containerAspectRatio > imageAspectRatio) {
        scaledHeight = overlayRect.height;
        scaledWidth = imageWidth * (scaledHeight / imageHeight);
        offsetX = (overlayRect.width - scaledWidth) / 2;
        offsetY = 0;
    } else {
        scaledWidth = overlayRect.width;
        scaledHeight = imageHeight * (scaledWidth / imageWidth);
        offsetX = 0;
        offsetY = (overlayRect.height - scaledHeight) / 2;
    }

    const scaleX = scaledWidth / imageWidth;
    const scaleY = scaledHeight / imageHeight;

    detections.forEach(detection => {
        const [x1, y1, x2, y2] = detection.bbox;
        const box = document.createElement('div');
        box.className = `detection-box ${isCamera ? 'camera' : 'uploaded'} ${detection.class}`;
        
        box.style.left = `${x1 * scaleX + offsetX}px`;
        box.style.top = `${y1 * scaleY + offsetY}px`;
        box.style.width = `${(x2 - x1) * scaleX}px`;
        box.style.height = `${(y2 - y1) * scaleY}px`;

        const label = document.createElement('div');
        label.className = 'detection-label';
        
        const status = detection.class === 'on' ? 'On' : 'Off';
        label.innerHTML = `
            <span class="font-semibold">${status}</span>
            <span class="ml-1">(${(detection.confidence * 100).toFixed(1)}%)</span>
        `;

        if (isCamera) {
            label.style.opacity = '1';
            box.style.opacity = '0.8';
        }

        box.appendChild(label);

        box.addEventListener('mouseenter', () => {
            box.style.opacity = '0.9';
            label.style.opacity = '1';
        });

        box.addEventListener('mouseleave', () => {
            box.style.opacity = isCamera ? '0.8' : '0.6';
            if (!isCamera) {
                label.style.opacity = '0';
            }
        });

        detectionOverlay.appendChild(box);
    });
}

imageUpload.addEventListener('change', (event) => {
    const file = event.target.files[0];
    if (file) {
        fileNameDisplay.textContent = `Selected file: ${file.name}`;
        showToast(`Image selected: ${file.name}`, 'success');
    }
});

function startVideoStream() {
    if (eventSource) {
        eventSource.close();
    }

    eventSource = new EventSource('/video_feed');
    eventSource.onmessage = function(event) {
        const data = JSON.parse(event.data);
        videoFeed.src = `data:image/jpeg;base64,${data.image}`;
        updateDetectionBoxes(data.detections, data.dimensions.width, data.dimensions.height);
    };

    eventSource.onerror = function(error) {
        console.error('EventSource failed:', error);
        eventSource.close();
        showToast('Video stream connection failed', 'error');
    };
}

startBtn.addEventListener('click', () => {
    fetch('/start_detection')
        .then(response => {
            if (!response.ok) {
                throw new Error('Camera not detected. Please ensure your camera is connected and enabled.');
            }
            return response.json();
        })
        .then(data => {
            videoFeed.style.display = 'block';
            uploadedImage.style.display = 'none';
            startBtn.disabled = true;
            stopBtn.disabled = false;
            stopBtn.classList.remove('opacity-50', 'cursor-not-allowed', 'btn-secondary');
            stopBtn.classList.add('btn-primary', 'hover:brightness-110');
            
            startVideoStream();
            showToast('Camera detection started successfully!');
        })
        .catch(error => {
            showToast(error.message, 'error');
        });
});

stopBtn.addEventListener('click', () => {
    fetch('/stop_detection')
        .then(response => response.json())
        .then(data => {
            if (eventSource) {
                eventSource.close();
                eventSource = null;
            }
            
            videoFeed.src = '';
            videoFeed.style.display = 'none';
            detectionOverlay.innerHTML = '';
            startBtn.disabled = false;
            stopBtn.disabled = true;
            stopBtn.classList.remove('btn-primary', 'hover:brightness-110');
            stopBtn.classList.add('btn-secondary', 'opacity-50', 'cursor-not-allowed');
            
            onMonitorsSpan.textContent = '0';
            offMonitorsSpan.textContent = '0';
            showToast('Camera detection stopped.');
        });
});

exitBtn.addEventListener('click', () => {
    if (eventSource) {
        eventSource.close();
    }
    window.close();
});

uploadBtn.addEventListener('click', () => {
    if (!imageUpload.files.length) {
        showToast('Please select an image to upload', 'error');
        return;
    }

    const formData = new FormData();
    formData.append('file', imageUpload.files[0]);

    fetch('/upload_image', {
        method: 'POST',
        body: formData
    })
    .then(response => response.json())
    .then(data => {
        if (data.status === 'success') {
            if (eventSource) {
                eventSource.close();
                eventSource = null;
            }
            
            uploadedImage.src = `data:image/jpeg;base64,${data.data.image}`;
            uploadedImage.style.display = 'block';
            videoFeed.style.display = 'none';
            
            updateDetectionBoxes(
                data.data.detections,
                data.data.dimensions.width,
                data.data.dimensions.height
            );
            
            onMonitorsSpan.textContent = data.on_monitors;
            offMonitorsSpan.textContent = data.off_monitors;
            
            showToast('Image analyzed successfully!');
            fileNameDisplay.textContent = '';
        } else {
            showToast(data.message, 'error');
        }
    })
    .catch(error => {
        console.error('Error:', error);
        showToast('Failed to upload image', 'error');
    });
});

function updateMonitorCounts() {
    fetch('/get_monitor_counts')
        .then(response => response.json())
        .then(data => {
            onMonitorsSpan.textContent = data.on_monitors;
            offMonitorsSpan.textContent = data.off_monitors;
        });
}

setInterval(updateMonitorCounts, 1000);