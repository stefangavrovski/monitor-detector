# Monitor Detection System

**Course:** Introduction to AI  
**Faculty:** CST, SEE University  
**Semester:** 5th Semester (2024/2025)

## About

This is my AI project where I built a system that can detect computer monitors in images and videos, and tell whether they're turned on or off. I used YOLOv8 for object detection and trained it on a custom dataset I created.

The idea came to me when I was thinking about practical AI applications - imagine being able to automatically check which monitors are on in an office or lab to save energy, or count how many workstations are active at any time.

## How it works

The system uses a YOLO (You Only Look Once) model that I trained from scratch to recognize two classes:
- **on** - monitors that are powered on
- **off** - monitors that are powered off

I built a web interface using Flask where you can either:
1. Use your webcam for live detection
2. Upload images to detect monitors in them

The detection shows bounding boxes around each monitor and counts how many are on/off in real-time.

## Project Structure

```
MonitorDetection/
├── app.py                  # Main Flask application
├── training_script.py      # Script I used to train the model
├── config.yaml            # Dataset configuration for training
├── requirements.txt       # All the dependencies
├── data/
│   ├── images/
│   │   ├── train/        # Training images
│   │   └── val/          # Validation images
│   └── labels/
│       ├── train/        # Training labels (YOLO format)
│       └── val/          # Validation labels
├── runs/detect/          # Training outputs and model weights
│   └── train7/           # My best training run
│       └── weights/
│           └── best.pt   # The model I'm using
└── templates/            # Web interface files
    ├── index.html
    ├── styles.css
    └── app.js
```

## Dataset

I collected and labeled my own dataset of monitor images. It includes monitors in different:
- Lighting conditions
- Angles and perspectives
- States (on/off)
- Backgrounds

Total images: around 200+ images split between training and validation sets

Each image is annotated in YOLO format with bounding boxes for each monitor.

## Training Process

I tried multiple training runs (you can see train, train2, train3... up to train7 in the runs folder). Each time I tweaked the hyperparameters to get better results.

### Key training parameters I used:
- **Base model:** YOLOv8s (small variant - good balance between speed and accuracy)
- **Epochs:** 300 (with early stopping patience of 100)
- **Image size:** 640x640
- **Batch size:** 8
- **Optimizer:** AdamW
- **Learning rate:** 1e-3 with decay to 1e-5

### Data Augmentation

I implemented custom augmentations specifically for monitor detection:
- Random brightness/contrast adjustments
- Gaussian noise and blur
- Random shadows and fog effects
- Sun flares (to simulate reflections on screens)
- Rotation, scaling, and translation
- Mosaic and mixup augmentation

The augmentations help the model generalize better to different lighting conditions and environments.

## Results

After 7 training attempts, I got decent results with train7. The model can:
- Detect monitors at various angles
- Distinguish between on/off states pretty reliably
- Handle different lighting conditions
- Filter out false positives using size and brightness checks

## Web Application Features

The Flask app includes:
- **Live webcam detection** - real-time monitor detection using your camera
- **Image upload** - upload any image to detect monitors
- **Count tracking** - displays how many monitors are on vs off
- **Smoothing** - uses a buffer to avoid flickering counts in live mode
- **Confidence filtering** - only shows detections above 65% confidence
- **False positive filtering** - checks brightness, size, and other features to reduce errors

## How to run it

1. **Install dependencies:**
   ```bash
   pip install -r requirements.txt
   ```

2. **Run the Flask app:**
   ```bash
   python app.py
   ```

3. **Open your browser:**
   ```
   http://localhost:5000
   ```

4. Click "Start Detection" to use your webcam, or upload an image to test it out!

## Training Your Own Model

If you want to retrain the model with your own data:

1. Update `config.yaml` with your dataset paths
2. Run the training script:
   ```bash
   python training_script.py
   ```
3. The trained models will be saved in `runs/detect/trainX/weights/`

## Tech Stack

- **Python** - main programming language
- **PyTorch** - deep learning framework (used by YOLO)
- **Ultralytics YOLOv8** - object detection model
- **Flask** - web framework
- **OpenCV** - image processing
- **Albumentations** - advanced image augmentation
- **HTML/CSS/JavaScript** - frontend

## Challenges I faced

1. **Dataset creation** - Labeling all those images took forever! But it's super important for getting good results.

2. **False positives** - Initially, the model would detect random objects as monitors. I fixed this by adding post-processing filters based on size ratios and brightness levels.

3. **Distinguishing on/off states** - Sometimes it's hard even for humans to tell if a monitor is on (showing a dark image) or off. I added extra checks analyzing the brightness variance and color distribution in the detected regions.

4. **Real-time performance** - Had to balance accuracy with speed for the webcam feature. YOLOv8s was the right choice here.

5. **Training time** - Each training run took several hours. I learned to be patient and track my experiments carefully.

## What I learned

This project taught me a lot about:
- How object detection models actually work
- The importance of good training data
- Hyperparameter tuning and experiment tracking
- Building a full-stack AI application
- The gap between training accuracy and real-world performance

## Future improvements

If I had more time, I would:
- Collect more diverse data (different monitor types, outdoor monitors, etc.)
- Add more classes (maybe monitor brands or screen content categories)
- Deploy it to a cloud server so anyone can use it
- Add analytics to track monitor states over time
- Improve the UI with more interactive features

## Notes

- The model works best with monitors that are clearly visible and not too small in the frame
- Sometimes glossy surfaces or windows can be confused with monitors
- Lighting really matters - make sure the environment isn't too dark

## License

This project was created for educational purposes as part of university coursework.