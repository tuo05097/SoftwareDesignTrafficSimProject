import asyncio
import json
import random
from fastapi import FastAPI, WebSocket
from fastapi.middleware.cors import CORSMiddleware

app = FastAPI()

# This allows your frontend (running on a different port) to connect to this backend.
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"], # In a real production app, you'd restrict this to your frontend's domain.
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)


class Simulation:
    """
    Manages the state and logic of the traffic simulation.
    """
    def __init__(self):
        # Define the basic layout properties.
        self.road_width = 100
        self.screen_width = 800
        self.screen_height = 600

        # The initial state of the simulation.
        self.state = {
            "vehicles": {
                # A single car that will move on the North-South road.
                "car1": {
                    "x": self.screen_width / 2 - self.road_width / 4, 
                    "y": -50, # Start above the screen
                    "color": "#3b82f6" # A nice blue color
                }
            },
            "trafficLights": {
                # The North-South light is green, allowing the car to pass.
                "northSouth": "green",
                # The East-West light is red.
                "eastWest": "red"
            }
        }

    def tick(self):
        """
        Advances the simulation by one step.
        """
        # Get a reference to our car.
        car = self.state["vehicles"]["car1"]
        
        # The car moves downwards because its light is green.
        if self.state["trafficLights"]["northSouth"] == "green":
            car["y"] += 5
        
        # If the car has moved past the bottom of the screen, reset its
        # position back to the top to create a continuous loop.
        if car["y"] > self.screen_height:
            car["y"] = -50

    def get_state(self):
        """
        Returns the current state of the simulation.
        """
        return self.state

# --- WebSocket Endpoint ---
# This is the main communication channel with the frontend.
@app.websocket("/ws")
async def websocket_endpoint(websocket: WebSocket):
    await websocket.accept()
    simulation = Simulation()
    print("Frontend connected.")
    try:
        # Loop forever, sending updates to the frontend.
        while True:
            # 1. Advance the simulation by one step.
            simulation.tick()
            # 2. Get the new state.
            state = simulation.get_state()
            # 3. Send the new state to the frontend as a JSON string.
            await websocket.send_text(json.dumps(state))
            # 4. Wait for a short period to achieve a smooth frame rate (~60 FPS).
            await asyncio.sleep(1/60)
    except Exception as e:
        # This will happen if the user closes the browser tab.
        print(f"Client disconnected: {e}")
