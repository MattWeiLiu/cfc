# Computer Vision Team: Take-Home Technical Assessment

## Project Overview
This project aims to monitor the cooking process (real-time pot masking) using RGBT (RGB & Thermal) imaging. The system is built on ROS2 and utilizes deep learning for semantic segmentation.

## To-Do List

### Task 1: ROS2 & Image Processing 🛠️
- [ ] Initialize ROS2 Python package `rgbt_processor`.
- [ ] Implement `rgbt_subscriber_node` to:
    - [ ] Subscribe to the RGBT topic (compressed sensor data).
    - [ ] Decompress and split RGBT into RGB and Thermal channels.
    - [ ] Apply image enhancements to Thermal data for better visibility.
    - [ ] Republish split images to separate ROS topics.
- [ ] Create launch files for easy execution.

### Task 2: Segmentation Model Training 🧠
- [ ] Prepare segmentation dataset (Pot, Egg, Spatula, Container).
- [ ] Train a segmentation model (YOLOv8-seg or similar) using PyTorch.
- [ ] Evaluate model performance and hyperparameter tuning.
- [ ] Export model weights to `models/` directory.

### Task 3: Analysis & Scenario Logic 📝
- [ ] Document the implementation process and results.
- [ ] Answer scenario questions in `docs/scenarios.md`.
- [ ] Complete final README with setup instructions.

---

## Environment Setup

### 1. Conda Environment
```bash
conda env create -f environment.yaml
conda activate cv_assessment
```

### 2. ROS2 Workspace
```bash
mkdir -p ~/ros2_ws/src
ln -s $(pwd)/rgbt_processor ~/ros2_ws/src/
cd ~/ros2_ws
colcon build --packages-select rgbt_processor
source install/setup.bash
```

## Dataset
- **RGBT Bag**: [Google Drive Link](https://drive.google.com/drive/folders/1awtO_tcFQ6A5EQ8THoOseEsH5dmJQObw?usp=sharing)
