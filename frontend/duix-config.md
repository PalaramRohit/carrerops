# DUIx API Integration Configuration

## Overview
This project integrates DUIx AI video conferencing API for real-time interview analysis.

## Features Implemented
- Real-time emotion analysis (confidence, engagement, clarity)
- Speech pattern recognition
- Gesture and posture tracking
- AI-powered conversation insights
- Live scoring and feedback

## DUIx API Setup

### 1. Get DUIx API Key
- Visit: https://duix.ai/developers
- Sign up for developer account
- Generate API key
- Replace 'demo-key-12345' in firstpage.html with your actual key

### 2. API Endpoints
- WebSocket: wss://api.duix.ai/v1/realtime
- REST API: https://api.duix.ai/v1/
- Documentation: https://docs.duix.ai/

### 3. Configuration Options
```javascript
const DUIX_CONFIG = {
  apiKey: 'your-actual-api-key-here',
  endpoint: 'wss://api.duix.ai/v1/realtime',
  features: {
    emotionAnalysis: true,      // Real-time emotion detection
    speechAnalysis: true,       // Voice pattern analysis
    gestureRecognition: true,   // Hand/body gesture tracking
    realTimeScoring: true       // Live interview scoring
  },
  videoSettings: {
    resolution: '1280x720',
    frameRate: 30,
    audioSampleRate: 44100
  }
};
```

### 4. Available Analysis Features

#### Emotion Analysis
- Confidence levels
- Engagement metrics
- Clarity assessment
- Stress indicators
- Enthusiasm detection

#### Speech Analysis
- Clarity and articulation
- Speaking pace
- Volume consistency
- Filler word detection
- Vocabulary assessment

#### Gesture Recognition
- Hand movements
- Eye contact tracking
- Posture analysis
- Facial expressions
- Body language scoring

### 5. Real-time Data Structure
```javascript
{
  emotions: {
    confidence: 85.2,
    engagement: 92.1,
    clarity: 78.5,
    stress: 15.3
  },
  speech: {
    clarity: 88.7,
    pace: 75.2,
    volume: 82.1,
    fillerWords: 3
  },
  gestures: {
    handMovement: 65.4,
    eyeContact: 91.2,
    posture: 87.3,
    facialExpression: 89.1
  },
  overall_score: 84.2
}
```

### 6. Demo Mode
The current implementation includes a mock DUIx SDK for demonstration purposes.
Replace with actual DUIx SDK when you have API access.

### 7. Browser Requirements
- WebRTC support
- Camera/microphone permissions
- Modern browser (Chrome 80+, Firefox 75+, Safari 13+)

### 8. Usage Instructions
1. Click camera button to start video
2. Allow camera/microphone permissions
3. Click call button to start AI analysis
4. View real-time metrics in the analysis panel
5. Monitor AI insights in the chat section

### 9. Customization
- Modify emotion thresholds in updateEmotionBar()
- Adjust analysis intervals in startDuixAnalysis()
- Customize AI responses in addDuixAIResponse()
- Add new metrics in updateDuixAnalysis()

### 10. Troubleshooting
- Check browser console for errors
- Verify API key is valid
- Ensure camera/microphone permissions
- Check network connectivity for WebSocket