#!/usr/bin/env python3
import asyncio
import websockets
import json
import time
import random
from datetime import datetime
import threading
from http.server import HTTPServer, SimpleHTTPRequestHandler
import os

class ConferenceAnalyzer:
    def __init__(self):
        self.active_sessions = {}
        self.analysis_data = {}
    
    def start_session(self, session_id):
        """Start a new conference session"""
        self.active_sessions[session_id] = {
            'start_time': time.time(),
            'participants': [],
            'scores': {
                'communication': 0,
                'confidence': 0,
                'engagement': 0,
                'presentation': 0,
                'technical': 0,
                'problem_solving': 0
            }
        }
        return {"status": "session_started", "session_id": session_id}
    
    def analyze_frame(self, session_id, frame_data):
        """Analyze video frame and return AI scores"""
        if session_id not in self.active_sessions:
            return {"error": "Session not found"}
        
        # Simulate AI analysis
        scores = self.active_sessions[session_id]['scores']
        
        # Gradually increase scores with some randomness
        for key in scores:
            current = scores[key]
            change = random.uniform(-2, 5)  # Slight upward trend
            scores[key] = max(0, min(100, current + change))
        
        # Generate insights
        insights = self.generate_insights(scores)
        
        return {
            "session_id": session_id,
            "timestamp": datetime.now().isoformat(),
            "scores": scores,
            "insights": insights,
            "analysis": {
                "emotion": random.choice(["confident", "engaged", "focused", "professional"]),
                "speech_quality": random.uniform(70, 95),
                "eye_contact": random.uniform(60, 90),
                "posture": random.choice(["excellent", "good", "fair"])
            }
        }
    
    def generate_insights(self, scores):
        """Generate AI insights based on current scores"""
        insights = []
        
        if scores['communication'] > 80:
            insights.append("Excellent communication skills demonstrated")
        elif scores['communication'] > 60:
            insights.append("Good verbal communication observed")
        
        if scores['confidence'] > 85:
            insights.append("High confidence level detected")
        elif scores['confidence'] < 50:
            insights.append("Consider speaking with more conviction")
        
        if scores['engagement'] > 80:
            insights.append("Strong engagement with the conversation")
        
        if not insights:
            insights.append("Analysis in progress...")
        
        return insights
    
    def end_session(self, session_id):
        """End conference session and return final report"""
        if session_id not in self.active_sessions:
            return {"error": "Session not found"}
        
        session = self.active_sessions[session_id]
        duration = time.time() - session['start_time']
        
        final_report = {
            "session_id": session_id,
            "duration": duration,
            "final_scores": session['scores'],
            "summary": "Conference completed successfully",
            "recommendations": [
                "Continue practicing active listening",
                "Maintain professional posture",
                "Keep engaging with clear responses"
            ]
        }
        
        del self.active_sessions[session_id]
        return final_report

# Global analyzer instance
analyzer = ConferenceAnalyzer()

async def handle_websocket(websocket, path):
    """Handle WebSocket connections for real-time analysis"""
    session_id = None
    try:
        async for message in websocket:
            data = json.loads(message)
            action = data.get('action')
            
            if action == 'start_session':
                session_id = f"session_{int(time.time())}"
                response = analyzer.start_session(session_id)
                await websocket.send(json.dumps(response))
                
                # Start sending periodic updates
                asyncio.create_task(send_periodic_updates(websocket, session_id))
            
            elif action == 'analyze_frame':
                if session_id:
                    response = analyzer.analyze_frame(session_id, data.get('frame_data'))
                    await websocket.send(json.dumps(response))
            
            elif action == 'end_session':
                if session_id:
                    response = analyzer.end_session(session_id)
                    await websocket.send(json.dumps(response))
                    break
    
    except websockets.exceptions.ConnectionClosed:
        if session_id:
            analyzer.end_session(session_id)
    except Exception as e:
        print(f"WebSocket error: {e}")

async def send_periodic_updates(websocket, session_id):
    """Send periodic analysis updates"""
    try:
        while session_id in analyzer.active_sessions:
            # Simulate continuous analysis
            response = analyzer.analyze_frame(session_id, None)
            await websocket.send(json.dumps({
                "type": "periodic_update",
                **response
            }))
            await asyncio.sleep(2)  # Update every 2 seconds
    except:
        pass

class ConferenceHTTPHandler(SimpleHTTPRequestHandler):
    def do_GET(self):
        if self.path == '/api/status':
            self.send_response(200)
            self.send_header('Content-type', 'application/json')
            self.send_header('Access-Control-Allow-Origin', '*')
            self.end_headers()
            
            status = {
                "status": "online",
                "active_sessions": len(analyzer.active_sessions),
                "timestamp": datetime.now().isoformat()
            }
            self.wfile.write(json.dumps(status).encode())
        
        elif self.path == '/api/health':
            self.send_response(200)
            self.send_header('Content-type', 'application/json')
            self.send_header('Access-Control-Allow-Origin', '*')
            self.end_headers()
            
            health = {
                "service": "AI Conference Analyzer",
                "status": "healthy",
                "uptime": time.time(),
                "features": [
                    "Real-time video analysis",
                    "AI scoring system",
                    "WebSocket communication",
                    "Session management"
                ]
            }
            self.wfile.write(json.dumps(health).encode())
        
        else:
            # Serve static files
            super().do_GET()

def start_http_server():
    """Start HTTP server for static files and API"""
    os.chdir(os.path.dirname(os.path.abspath(__file__)))
    server = HTTPServer(('localhost', 8080), ConferenceHTTPHandler)
    print(f"HTTP Server running at http://localhost:8080")
    print(f"Serving files from: {os.getcwd()}")
    server.serve_forever()

def start_websocket_server():
    """Start WebSocket server for real-time communication"""
    print(f"WebSocket Server starting at ws://localhost:8765")
    
    async def main():
        start_server = websockets.serve(handle_websocket, "localhost", 8765)
        await start_server
        await asyncio.Future()  # Run forever
    
    asyncio.run(main())

if __name__ == "__main__":
    print("Starting AI Video Conference Backend...")
    print("=" * 50)
    
    # Start HTTP server in a separate thread
    http_thread = threading.Thread(target=start_http_server, daemon=True)
    http_thread.start()
    
    # Start WebSocket server in main thread
    try:
        start_websocket_server()
    except KeyboardInterrupt:
        print("\nServer stopped")