import express from "express";
import axios from "axios";
import multer from "multer";
import path from "path";
import fs from "fs";

const router = express.Router();

// ML Service configuration
const ML_SERVICE_URL = process.env.ML_SERVICE_URL || "http://localhost:5000";

// Configure multer for video uploads
const storage = multer.diskStorage({
  destination: function (req, file, cb) {
    const uploadDir = 'uploads/';
    if (!fs.existsSync(uploadDir)) {
      fs.mkdirSync(uploadDir, { recursive: true });
    }
    cb(null, uploadDir);
  },
  filename: function (req, file, cb) {
    const uniqueSuffix = Date.now() + '-' + Math.round(Math.random() * 1E9);
    cb(null, file.fieldname + '-' + uniqueSuffix + path.extname(file.originalname));
  }
});

const upload = multer({
  storage: storage,
  limits: {
    fileSize: 100 * 1024 * 1024, // 100MB limit
  },
  fileFilter: function (req, file, cb) {
    const allowedTypes = ['video/mp4', 'video/avi', 'video/mov', 'video/mkv', 'video/webm', 'image/gif'];
    if (allowedTypes.includes(file.mimetype)) {
      cb(null, true);
    } else {
      cb(new Error('Invalid file type. Only video files are allowed.'), false);
    }
  }
});

// Health check for ML service
router.get('/health', async (req, res) => {
  try {
    const response = await axios.get(`${ML_SERVICE_URL}/health`);
    res.json({
      status: 'connected',
      ml_service: response.data,
      timestamp: new Date().toISOString()
    });
  } catch (error) {
    res.status(503).json({
      status: 'disconnected',
      error: 'ML service is not available',
      details: error.message,
      timestamp: new Date().toISOString()
    });
  }
});

// Get available models
router.get('/models', async (req, res) => {
  try {
    const response = await axios.get(`${ML_SERVICE_URL}/models`);
    res.json(response.data);
  } catch (error) {
    res.status(500).json({
      error: 'Failed to fetch models',
      details: error.message
    });
  }
});

// Single video deepfake detection
router.post('/detect', upload.single('video'), async (req, res) => {
  try {
    if (!req.file) {
      return res.status(400).json({ error: 'No video file uploaded' });
    }

    const { sequence_length = 60, include_frames = false } = req.body;
    
    // Create form data for ML service
    const FormData = require('form-data');
    const form = new FormData();
    
    // Read the uploaded file and append to form
    const videoBuffer = fs.readFileSync(req.file.path);
    form.append('video', videoBuffer, {
      filename: req.file.originalname,
      contentType: req.file.mimetype
    });
    form.append('sequence_length', sequence_length);
    form.append('include_frames', include_frames);

    // Send to ML service
    const response = await axios.post(`${ML_SERVICE_URL}/detect`, form, {
      headers: {
        ...form.getHeaders(),
      },
      timeout: 300000, // 5 minutes timeout
    });

    // Clean up uploaded file
    fs.unlinkSync(req.file.path);

    res.json({
      ...response.data,
      uploaded_file: req.file.originalname,
      processing_timestamp: new Date().toISOString()
    });

  } catch (error) {
    // Clean up uploaded file on error
    if (req.file && fs.existsSync(req.file.path)) {
      fs.unlinkSync(req.file.path);
    }

    if (error.response) {
      res.status(error.response.status).json({
        error: 'ML service error',
        details: error.response.data
      });
    } else if (error.code === 'ECONNREFUSED') {
      res.status(503).json({
        error: 'ML service is not available',
        details: 'Please ensure the Python ML service is running'
      });
    } else {
      res.status(500).json({
        error: 'Processing failed',
        details: error.message
      });
    }
  }
});

// Batch video processing
router.post('/batch-detect', upload.array('videos', 10), async (req, res) => {
  try {
    if (!req.files || req.files.length === 0) {
      return res.status(400).json({ error: 'No video files uploaded' });
    }

    const { sequence_length = 60 } = req.body;
    
    // Create form data for ML service
    const FormData = require('form-data');
    const form = new FormData();
    
    // Add all videos to form
    req.files.forEach(file => {
      const videoBuffer = fs.readFileSync(file.path);
      form.append('videos', videoBuffer, {
        filename: file.originalname,
        contentType: file.mimetype
      });
    });
    
    form.append('sequence_length', sequence_length);

    // Send to ML service
    const response = await axios.post(`${ML_SERVICE_URL}/batch-detect`, form, {
      headers: {
        ...form.getHeaders(),
      },
      timeout: 600000, // 10 minutes timeout for batch processing
    });

    // Clean up uploaded files
    req.files.forEach(file => {
      if (fs.existsSync(file.path)) {
        fs.unlinkSync(file.path);
      }
    });

    res.json({
      ...response.data,
      uploaded_files: req.files.map(f => f.originalname),
      processing_timestamp: new Date().toISOString()
    });

  } catch (error) {
    // Clean up uploaded files on error
    if (req.files) {
      req.files.forEach(file => {
        if (fs.existsSync(file.path)) {
          fs.unlinkSync(file.path);
        }
      });
    }

    if (error.response) {
      res.status(error.response.status).json({
        error: 'ML service error',
        details: error.response.data
      });
    } else if (error.code === 'ECONNREFUSED') {
      res.status(503).json({
        error: 'ML service is not available',
        details: 'Please ensure the Python ML service is running'
      });
    } else {
      res.status(500).json({
        error: 'Batch processing failed',
        details: error.message
      });
    }
  }
});

// Get processing statistics
router.get('/stats', async (req, res) => {
  try {
    const [healthResponse, modelsResponse] = await Promise.all([
      axios.get(`${ML_SERVICE_URL}/health`),
      axios.get(`${ML_SERVICE_URL}/models`)
    ]);

    res.json({
      service_status: healthResponse.data,
      available_models: modelsResponse.data.models?.length || 0,
      device_info: {
        current_device: modelsResponse.data.current_device,
        gpu_available: healthResponse.data.gpu_available
      },
      timestamp: new Date().toISOString()
    });

  } catch (error) {
    res.status(500).json({
      error: 'Failed to fetch statistics',
      details: error.message
    });
  }
});

export default router;
