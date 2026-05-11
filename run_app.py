import uvicorn
import webbrowser
import threading
import os
import time

def start_api():
    from api import app
    uvicorn.run(app, host="127.0.0.1", port=8000)

if __name__ == "__main__":
    # Start API in a separate thread
    api_thread = threading.Thread(target=start_api, daemon=True)
    api_thread.start()
    
    print("Starting API server...")
    time.sleep(2) # Give it a second to start
    
    # Open the frontend in the browser
    frontend_path = os.path.abspath("frontend/index.html")
    print(f"Opening frontend: {frontend_path}")
    webbrowser.open(f"file://{frontend_path}")
    
    # Keep the main thread alive
    try:
        while True:
            time.sleep(1)
    except KeyboardInterrupt:
        print("Shutting down...")
