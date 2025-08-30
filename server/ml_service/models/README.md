# Deepfake Detection Models

This directory should contain the trained deepfake detection models (.pt files) for the service to function properly.

## Downloading Models

The trained models can be downloaded from the official Google Drive repository:
[Download Trained Models](https://drive.google.com/drive/folders/1UX8jXUXyEjhLLZ38tcgOwGsZ6XFSLDJ-?usp=sharing)

## Available Models

Based on the original project, the following models are available with different accuracy levels:

| Model Name | Accuracy | Frames | Description |
|------------|----------|---------|-------------|
| model_84_acc_10_frames_final_data.pt | 84.21% | 10 | Fastest processing, lower accuracy |
| model_87_acc_20_frames_final_data.pt | 87.79% | 20 | Good balance of speed and accuracy |
| model_89_acc_40_frames_final_data.pt | 89.35% | 40 | Better accuracy, moderate processing time |
| model_90_acc_60_frames_final_data.pt | 90.59% | 60 | High accuracy, slower processing |
| model_91_acc_80_frames_final_data.pt | 91.50% | 80 | Very high accuracy, slower processing |
| model_93_acc_100_frames_final_data.pt | 93.59% | 100 | Highest accuracy, slowest processing |

## Setup Instructions

1. Download the model files from the Google Drive link above
2. Place the .pt files in this `models/` directory
3. Ensure the files have the correct naming convention (e.g., `model_XX_acc_YY_frames_final_data.pt`)
4. Restart the ML service

## Model Selection

The service automatically selects the best model based on:
- The requested sequence length (number of frames)
- Available model accuracy
- If no exact match is found, it uses the closest available model

## File Structure

```
models/
├── README.md
├── model_84_acc_10_frames_final_data.pt
├── model_87_acc_20_frames_final_data.pt
├── model_89_acc_40_frames_final_data.pt
├── model_90_acc_60_frames_final_data.pt
├── model_91_acc_80_frames_final_data.pt
└── model_93_acc_100_frames_final_data.pt
```

## Troubleshooting

- **No models found**: Ensure you have downloaded and placed the .pt files in this directory
- **Model loading errors**: Check that the model files are not corrupted and have the correct format
- **CUDA errors**: The service automatically falls back to CPU if CUDA is not available

## Performance Notes

- Models with fewer frames (10-20) process faster but may have lower accuracy
- Models with more frames (80-100) provide higher accuracy but take longer to process
- GPU acceleration (CUDA) significantly improves processing speed
- The service automatically selects the optimal model for your requested frame count
