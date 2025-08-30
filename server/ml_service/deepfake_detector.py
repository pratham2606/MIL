import torch
import torchvision
from torchvision import transforms, models
from torch.utils.data import Dataset
import os
import numpy as np
import cv2
import face_recognition
from torch.autograd import Variable
import time
from torch import nn
import json
import glob
import copy
from PIL import Image as pImage

class Model(nn.Module):
    def __init__(self, num_classes, latent_dim=2048, lstm_layers=1, hidden_dim=2048, bidirectional=False):
        super(Model, self).__init__()
        model = models.resnext50_32x4d(pretrained=True)
        self.model = nn.Sequential(*list(model.children())[:-2])
        self.lstm = nn.LSTM(latent_dim, hidden_dim, lstm_layers, bidirectional)
        self.relu = nn.LeakyReLU()
        self.dp = nn.Dropout(0.4)
        self.linear1 = nn.Linear(2048, num_classes)
        self.avgpool = nn.AdaptiveAvgPool2d(1)

    def forward(self, x):
        batch_size, seq_length, c, h, w = x.shape
        x = x.view(batch_size * seq_length, c, h, w)
        fmap = self.model(x)
        x = self.avgpool(fmap)
        x = x.view(batch_size, seq_length, 2048)
        x_lstm, _ = self.lstm(x, None)
        return fmap, self.dp(self.linear1(x_lstm[:, -1, :]))

class ValidationDataset(Dataset):
    def __init__(self, video_names, sequence_length=60, transform=None):
        self.video_names = video_names
        self.transform = transform
        self.count = sequence_length

    def __len__(self):
        return len(self.video_names)

    def __getitem__(self, idx):
        video_path = self.video_names[idx]
        frames = []
        a = int(100/self.count)
        first_frame = np.random.randint(0, a)
        
        for i, frame in enumerate(self.frame_extract(video_path)):
            faces = face_recognition.face_locations(frame)
            try:
                top, right, bottom, left = faces[0]
                frame = frame[top:bottom, left:right, :]
            except:
                pass
            frames.append(self.transform(frame))
            if len(frames) == self.count:
                break
        
        return torch.stack(frames)

    def frame_extract(self, path):
        vidObj = cv2.VideoCapture(path)
        success = 1
        while success:
            success, image = vidObj.read()
            if success:
                yield image

class DeepfakeDetector:
    def __init__(self, models_dir="models"):
        self.models_dir = models_dir
        self.im_size = 112
        self.mean = [0.485, 0.456, 0.406]
        self.std = [0.229, 0.224, 0.225]
        self.device = 'cuda' if torch.cuda.is_available() else 'cpu'
        
        self.train_transforms = transforms.Compose([
            transforms.ToPILImage(),
            transforms.Resize((self.im_size, self.im_size)),
            transforms.ToTensor(),
            transforms.Normalize(self.mean, self.std)
        ])
        
        self.model = None
        self.load_model()

    def load_model(self, sequence_length=60):
        """Load the appropriate model based on sequence length"""
        model_files = glob.glob(os.path.join(self.models_dir, "*.pt"))
        sequence_models = [f for f in model_files if f"_{sequence_length}_" in f]
        
        if len(sequence_models) == 0:
            # Use default model if specific one not found
            model_files = [f for f in model_files if "100" in f]  # Default to 100 frames
            if model_files:
                model_path = model_files[0]
            else:
                raise FileNotFoundError("No models found in models directory")
        elif len(sequence_models) == 1:
            model_path = sequence_models[0]
        else:
            # Use the most accurate model for the sequence length
            model_path = max(sequence_models, key=lambda x: float(x.split('_acc_')[1].split('_')[0]))
        
        # Load model
        self.model = Model(2).to(self.device)
        self.model.load_state_dict(torch.load(model_path, map_location=self.device))
        self.model.eval()
        
        return model_path

    def predict(self, video_path, sequence_length=60):
        """Predict if video is real or fake"""
        try:
            # Load and preprocess video
            video_dataset = ValidationDataset([video_path], sequence_length=sequence_length, transform=self.train_transforms)
            
            if len(video_dataset) == 0:
                return {"error": "No frames extracted from video"}
            
            # Get video data
            video_data = video_dataset[0].unsqueeze(0).to(self.device)
            
            # Make prediction
            with torch.no_grad():
                _, output = self.model(video_data)
                probabilities = torch.softmax(output, dim=1)
                prediction = torch.argmax(probabilities, dim=1).item()
                confidence = probabilities[0][prediction].item()
            
            # Convert prediction to label
            result = "REAL" if prediction == 1 else "FAKE"
            
            return {
                "prediction": result,
                "confidence": round(confidence * 100, 2),
                "raw_prediction": prediction,
                "sequence_length": sequence_length
            }
            
        except Exception as e:
            return {"error": str(e)}

    def extract_frames_with_faces(self, video_path, max_frames=10):
        """Extract frames with detected faces for visualization"""
        frames = []
        face_frames = []
        
        cap = cv2.VideoCapture(video_path)
        frame_count = 0
        
        while cap.isOpened() and frame_count < max_frames:
            ret, frame = cap.read()
            if not ret:
                break
                
            # Convert BGR to RGB
            rgb_frame = cv2.cvtColor(frame, cv2.COLOR_BGR2RGB)
            
            # Detect faces
            face_locations = face_recognition.face_locations(rgb_frame)
            
            if len(face_locations) > 0:
                top, right, bottom, left = face_locations[0]
                # Add padding around face
                padding = 40
                top = max(0, top - padding)
                bottom = min(frame.shape[0], bottom + padding)
                left = max(0, left - padding)
                right = min(frame.shape[1], right + padding)
                
                face_frame = frame[top:bottom, left:right]
                face_frames.append(face_frame)
                frames.append(frame)
                frame_count += 1
        
        cap.release()
        
        return frames, face_frames

    def get_model_info(self):
        """Get information about available models"""
        model_files = glob.glob(os.path.join(self.models_dir, "*.pt"))
        models_info = []
        
        for model_file in model_files:
            filename = os.path.basename(model_file)
            if "_acc_" in filename and "_frames_" in filename:
                parts = filename.split("_")
                try:
                    acc_idx = parts.index("acc") + 1
                    frames_idx = parts.index("frames") + 1
                    accuracy = float(parts[acc_idx])
                    frames = int(parts[frames_idx])
                    models_info.append({
                        "filename": filename,
                        "accuracy": accuracy,
                        "frames": frames,
                        "path": model_file
                    })
                except (ValueError, IndexError):
                    continue
        
        return sorted(models_info, key=lambda x: x["accuracy"], reverse=True)
