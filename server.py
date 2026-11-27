from flask import Flask, request, jsonify
from threading import BoundedSemaphore, Lock
from collections import defaultdict, deque
import os
import time

# Create Flask application
app = Flask(__name__)

# Maximum 4 simultaneous processing requests
slots = BoundedSemaphore(4)

# Thread synchronization
lock = Lock()

# Store request history
seen = defaultdict(deque)

# Enable or disable protection
PROTECTED = os.getenv("PROTECTED", "0") == "1"


# Health check endpoint
@app.get("/health")
def health():

    return jsonify(
        status="ok",
        protected=PROTECTED
    )


# Main processing endpoint
@app.get("/work")
def work():

    client = request.headers.get(
        "X-Lab-Client", "unknown"
    )[:32]

    # Apply rate limiting
    if PROTECTED:

        now = time.monotonic()

        with lock:

            history = seen[client]

            while history and now - history[0] > 10:
                history.popleft()

            if len(history) >= 5:

                return jsonify(
                    error="lab rate limit"
                ), 429

            history.append(now)

    # Check server capacity
    if not slots.acquire(timeout=0.25):

        return jsonify(
            error="busy"
        ), 503

    try:

        time.sleep(0.15)

        return jsonify(
            status="completed",
            client=client
        ), 200

    finally:

        slots.release()


# Start Flask server
if __name__ == "__main__":

    app.run(
        host="127.0.0.1",
        port=5000,
        threaded=True,
        debug=False
    )
    