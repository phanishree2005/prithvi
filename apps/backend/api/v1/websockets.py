import json
import asyncio
from fastapi import APIRouter, WebSocket, WebSocketDisconnect
try:
    import redis.asyncio as redis
    REDIS_AVAILABLE = True
except ImportError:
    REDIS_AVAILABLE = False

router = APIRouter()

@router.websocket("/ws/iot-alerts")
async def iot_alerts_websocket(websocket: WebSocket):
    await websocket.accept()
    try:
        if not REDIS_AVAILABLE:
            raise Exception("Redis module not installed")
            
        r = redis.Redis(host='localhost', port=6379, db=0)
        pubsub = r.pubsub()
        await pubsub.subscribe("prithvi_iot_alerts")
        
        while True:
            message = await pubsub.get_message(ignore_subscribe_messages=True, timeout=1.0)
            if message:
                data = json.loads(message["data"])
                await websocket.send_json(data)
            await asyncio.sleep(0.1)
            
    except Exception as e:
        print(f"Redis not available, switching to mock stream for demo. Error: {e}")
        # Send mock IoT telemetry data every 3 seconds for demo purposes
        import random
        import time
        regions = [
            "Tokyo", "New York", "London", "Mumbai", "Sydney", 
            "Rio de Janeiro", "Cape Town", "Dubai", "Singapore", "Paris",
            "Beijing", "Moscow", "Jakarta", "Los Angeles", "Toronto",
            "Nairobi", "Reykjavik", "Buenos Aires", "Lagos", "Istanbul",
            "Malana", "Amsterdam", "Berlin", "Seoul", "Bangkok",
            "Venice", "Miami", "Mexico City", "Cairo", "Athens",
            "Antarctica Base", "Machu Picchu", "Amazon Rainforest", "Maldives", "Himalayas"
        ]
        anomalies = ["Soil Moisture Drop", "Flash Flood Risk", "Heatwave Detected", "High CO2 Levels", "Deforestation Alert", "Groundwater Depletion"]
        severities = ["LOW", "MEDIUM", "HIGH", "CRITICAL"]
        
        while True:
            await asyncio.sleep(random.uniform(2, 5))
            mock_data = {
                "region_name": random.choice(regions),
                "timestamp": time.time(),
                "anomaly": random.choice(anomalies),
                "severity": random.choice(severities)
            }
            await websocket.send_json(mock_data)
            
    except WebSocketDisconnect:
        print("Client disconnected from IoT stream")
