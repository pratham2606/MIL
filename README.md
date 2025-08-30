# Samyak = Right/Correct.

#User Workflow:
1. A user logs in → a little animation that take user to
homepage.
2. Homepage has Duolingo/candy crush like levels, having
buttons like profile, study material. (its UI may like
monkeytype).
3. In profile: - we have user's data badges, certificate, and
other details.
4. In Study material: - we have 7 modules with 3 or so
questions in each module.
5. At the end of 7th module, a certification exam of 7 questions
each from one module.
6. If passed gets a certificate.
7. In homepage: - each passing level gets us some points on
bases of which we get badges like clash of clans (bronze1,2;
silver1,2; gold1,2; diamond) with 7 levels and 8th upcoming

## 🆕 New Feature: Deepfake Detection

The project now includes an integrated **Deepfake Detection System** that allows users to analyze videos and determine if they are real or AI-generated using advanced machine learning models.

### 🔍 What is Deepfake Detection?

Deepfake detection is the process of identifying whether a video has been manipulated using artificial intelligence to create fake content. This system uses state-of-the-art deep learning models (ResNext + LSTM) to analyze video frames and detect inconsistencies that indicate manipulation.

### ✨ Features

- **Video Upload**: Support for multiple video formats (MP4, AVI, MOV, MKV, WEBM, GIF)
- **Multiple Accuracy Levels**: Choose from 6 different models with accuracy ranging from 84% to 94%
- **Frame Analysis**: Optional detailed frame-by-frame analysis with face detection
- **Real-time Processing**: Fast analysis with progress tracking
- **Batch Processing**: Process multiple videos simultaneously
- **GPU Acceleration**: Automatic CUDA support for faster processing

### 🚀 Getting Started

#### Prerequisites

- Python 3.8+ with pip
- Node.js 16+ with npm
- CUDA-compatible GPU (optional, for faster processing)

#### Installation

1. **Clone the repository**
   ```bash
   git clone <repository-url>
   cd wamil-main
   ```

2. **Install Python ML Service Dependencies**
   ```bash
   cd server/ml_service
   python start.py --install
   ```

3. **Download Trained Models**
   - Visit: [Download Trained Models](https://drive.google.com/drive/folders/1UX8jXUXyEjhLLZ38tcgOwGsZ6XFSLDJ-?usp=sharing)
   - Place the `.pt` files in `server/ml_service/models/` directory

4. **Install Node.js Dependencies**
   ```bash
   cd ../../
   npm install
   cd server && npm install
   cd ../frontend && npm install
   ```

#### Running the Application

1. **Start the Python ML Service**
   ```bash
   cd server/ml_service
   python start.py
   ```
   The ML service will run on `http://localhost:5000`

2. **Start the Node.js Backend**
   ```bash
   cd ../
   npm run dev
   ```
   The backend will run on `http://localhost:4000`

3. **Start the React Frontend**
   ```bash
   cd ../frontend
   npm run dev
   ```
   The frontend will run on `http://localhost:5173`

### 📱 Using Deepfake Detection

1. **Navigate to Deepfake Detection**
   - Login to the application
   - Click the "🔍 Deepfake Detection" button on the homepage

2. **Upload a Video**
   - Drag and drop or click to select a video file
   - Supported formats: MP4, AVI, MOV, MKV, WEBM, GIF
   - Maximum file size: 100MB

3. **Configure Analysis Settings**
   - **Sequence Length**: Choose the number of frames to analyze
     - 10 frames: Fastest (84% accuracy)
     - 20 frames: Balanced (88% accuracy)
     - 40 frames: Good (89% accuracy)
     - 60 frames: Better (91% accuracy)
     - 80 frames: High (91% accuracy)
     - 100 frames: Best (94% accuracy)
   - **Include Frames**: Enable for detailed frame analysis (slower)

4. **Analyze Video**
   - Click "🔍 Analyze Video" to start processing
   - Monitor progress with the progress bar
   - Wait for results (processing time depends on video length and settings)

5. **View Results**
   - **Prediction**: REAL or FAKE with confidence percentage
   - **Confidence**: How certain the model is about the prediction
   - **Frames Analyzed**: Number of frames processed
   - **Processing Device**: CPU or GPU used
   - **Frame Analysis**: Visual breakdown of analyzed frames (if enabled)

### 🏗️ Architecture

The deepfake detection system is built with a microservices architecture:

```
┌─────────────────┐    ┌──────────────────┐    ┌─────────────────┐
│   React Frontend │    │  Node.js Backend │    │ Python ML Service│
│                 │    │                  │    │                 │
│ - Video Upload  │───▶│ - File Handling  │───▶│ - Model Loading │
│ - Results Display│◀───│ - API Proxy      │◀───│ - Video Analysis│
│ - User Interface│    │ - Authentication │    │ - Prediction    │
└─────────────────┘    └──────────────────┘    └─────────────────┘
```

### 🔧 Configuration

#### Environment Variables

Create a `.env` file in the `server` directory:

```env
ML_SERVICE_URL=http://localhost:5000
PORT=4000
MONGODB_URI=your_mongodb_connection_string
JWT_SECRET=your_jwt_secret
```

#### Model Configuration

The system automatically selects the best model based on:
- Requested sequence length
- Available model accuracy
- Hardware capabilities (GPU/CPU)

### 📊 Model Performance

| Model | Accuracy | Frames | Processing Speed | Use Case |
|-------|----------|---------|------------------|----------|
| 10 frames | 84.21% | 10 | Fastest | Quick analysis, low accuracy needed |
| 20 frames | 87.79% | 20 | Fast | General purpose, good balance |
| 40 frames | 89.35% | 40 | Medium | Better accuracy, moderate speed |
| 60 frames | 90.59% | 60 | Medium-Slow | High accuracy, slower processing |
| 80 frames | 91.50% | 80 | Slow | Very high accuracy, slower processing |
| 100 frames | 93.59% | 100 | Slowest | Highest accuracy, slowest processing |

### 🚨 Troubleshooting

#### Common Issues

1. **ML Service Not Available**
   - Ensure Python service is running on port 5000
   - Check if all dependencies are installed
   - Verify model files are in the correct directory

2. **Model Loading Errors**
   - Download models from the provided Google Drive link
   - Ensure models have correct naming convention
   - Check file permissions

3. **CUDA Errors**
   - The service automatically falls back to CPU
   - Install CUDA toolkit if GPU acceleration is desired
   - Check GPU compatibility

4. **File Upload Issues**
   - Verify file format is supported
   - Check file size (max 100MB)
   - Ensure stable internet connection

#### Performance Optimization

- Use GPU acceleration when available
- Choose appropriate frame count for your needs
- Disable frame analysis for faster processing
- Process videos during off-peak hours

### 🔒 Security Features

- File type validation
- File size limits
- Secure file handling
- Automatic cleanup of uploaded files
- Authentication required for access

### 📈 Future Enhancements

- [ ] Real-time video streaming analysis
- [ ] Audio deepfake detection
- [ ] Batch processing improvements
- [ ] Cloud deployment options
- [ ] API rate limiting
- [ ] Advanced analytics dashboard

### 🤝 Contributing

We welcome contributions to improve the deepfake detection system:

1. Fork the repository
2. Create a feature branch
3. Make your changes
4. Add tests if applicable
5. Submit a pull request

### 📄 License

This project is licensed under the GPL v3 License - see the [LICENSE](LICENSE) file for details.

### 🙏 Acknowledgments

- Original deepfake detection research and models
- PyTorch and computer vision community
- Open source contributors

---

**Note**: The deepfake detection system requires trained models to function. Please download the models from the provided Google Drive link before using the system.
