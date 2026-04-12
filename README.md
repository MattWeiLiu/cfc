# Computer Vision Team: Take-Home Technical Assessment

## 1. 環境設定

### Conda 環境配置
請確保您的系統已安裝 `conda` 或 `mamba`。
```bash
conda env create -f environment.yaml
conda activate cv_assessment
```

### ROS2 模組建置
```bash
mkdir -p ~/ros2_ws/src
ln -s $(pwd)/rgbt_processor ~/ros2_ws/src/
cd ~/ros2_ws
colcon build --packages-select rgbt_processor
source install/setup.bash
```
---

## 2. 實作過程

### RGBT 影像處理 (`rgbt_subscriber_node.py`)
1. **解碼**: 接收 CompressedImage 並透過 `np.frombuffer` 和 `cv2.imdecode` 讀取資料。
2. **切分**: 根據結構，若影像通道為 4 (RGBA)，我們將前三個通道提取為 RGB，最後一通道提取為 Thermal。
3. **特徵增強**: 為了讓純熱感影像更容易辨識溫度差異，我們先使用 Min-Max Normalization 將數值正規化到 0-255，再套用 `cv2.COLORMAP_INFERNO` ColorMap 將其轉成彩色熱像圖。

### 模型訓練說明 (`train_segmentation.ipynb`)
由於沒有具體提供標註後的 Dataset，因此建立一份 [Jupyter Notebook Script](./rgbt_processor/scripts/train_segmentation.ipynb) 來說明 YOLOv8 Segmentation 的訓練流程：
1. 定義 `data.yaml` 來指向客製化料理資料的結構與類別 (`egg`, `pot`, `spatula`, `container`)。
2. 匯入 Ultralytics 與初始化預訓練參數（如 `yolov8n-seg.pt`），優化實時效能表現。

---

## 3. 分析與觀察

- **Thermal 特性**: 常見物體如發熱的鍋具、烹調中的蛋，會有明顯的熱區 (Hot spot)。將熱感影像套用 `INFERNO` 或 `HOT` 濾鏡可以極大化熱點與背景的差異。
- **分割任務挑戰**: 在實際料理場景中，鍋鏟常會阻擋到鍋具或內容物。針對此類遮擋 (Occlusion)，需要充足的多角度標註資料或嘗試融合 (Sensor Fusion) RGBT 重疊區域。

---

## 4. 結果 (Results)

執行以下指令可啟動影像處理節點：
```bash
ros2 launch rgbt_processor processor_launch.py
```
