# app.py
print("--- I AM LOADING THE NEWLY EDITED APP.PY ---")

from flask import Flask, render_template, request, jsonify
from dotenv import load_dotenv
load_dotenv()
from chain import get_rag_chain  # Import our chain-builder function
import os

# Set up Flask app
app = Flask(__name__)

# Load the RAG chain globally on startup
try:
    rag_chain = get_rag_chain()
    print("RAG chain loaded successfully.")
except Exception as e:
    print(f"Error loading RAG chain: {e}")
    rag_chain = None


@app.route("/")
def index():
    """Render the main chat page."""
    return render_template("index.html")


@app.route("/get", methods=["POST"])
def get_bot_response():
    """Handle the user's query and return the bot's response."""

    if not rag_chain:
        return jsonify({"answer": "Error: RAG chain is not loaded."})

    try:
        # Get the user's message from the POST request
        user_message = request.json.get("message")

        if not user_message:
            return jsonify({"answer": "Error: No message provided."})

        # Get the response from the RAG chain
        # The .invoke() method runs the entire chain
        response = rag_chain.invoke(user_message)

        return jsonify({"answer": response})

    except Exception as e:
        print(f"Error during chain invocation: {e}")
        return jsonify({"answer": f"An error occurred: {e}"})


if __name__ == "__main__":
    # Get port from environment variable or default to 5000
    port = int(os.environ.get("PORT", 5000))
    app.run(host="0.0.0.0", port=port, debug=True)
