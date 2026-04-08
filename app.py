# app.py - Flask Backend Server for TemporLA

import os
import json
import logging
from flask import Flask, request, jsonify
from flask_cors import CORS
from dotenv import load_dotenv

# Load environment variables
load_dotenv()

# Import LLM module
from llm import AnalyticsChatbot, get_available_actions, load_combined

# Configure logging
logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)

# Initialize Flask app
app = Flask(__name__)
CORS(app)  # Enable CORS for frontend

# Global chatbot instance
chatbot = None


def init_chatbot():
    """Initialize the chatbot on startup."""
    global chatbot
    try:
        logger.info("Initializing chatbot...")
        chatbot = AnalyticsChatbot()
        logger.info("Chatbot initialized successfully")
    except Exception as e:
        logger.error(f"Failed to initialize chatbot: {e}")
        chatbot = None


def get_mock_analytics():
    """Return mock analytics data when backend data is unavailable."""
    return {
        "totalEvents": 12847,
        "topAction": "User Login",
        "mostActiveGroup": "Engineering",
        "keyInsight": "Peak activity occurs between 10 AM - 2 PM on weekdays."
    }


def get_mock_ena_data():
    """Return mock ENA data."""
    return {
        "nodes": [
            {"id": "action_1", "label": "Reading", "group": "cognitive"},
            {"id": "action_2", "label": "Writing", "group": "behavioral"},
            {"id": "action_3", "label": "Discussion", "group": "social"},
            {"id": "action_4", "label": "Reflection", "group": "metacognitive"},
        ],
        "edges": [
            {"source": "action_1", "target": "action_2", "weight": 0.75},
            {"source": "action_2", "target": "action_3", "weight": 0.62},
            {"source": "action_3", "target": "action_4", "weight": 0.58},
            {"source": "action_1", "target": "action_4", "weight": 0.45},
        ],
        "groups": {
            "Group A": {"Reading": 45, "Writing": 32, "Discussion": 28},
            "Group B": {"Reading": 38, "Writing": 41, "Discussion": 35},
        }
    }


def get_mock_temporal_data():
    """Return mock temporal data."""
    return {
        "timeRange": {"start": 0, "end": 100},
        "bins": {
            "0-10": {"Reading": 12, "Writing": 8, "Discussion": 5},
            "10-20": {"Reading": 15, "Writing": 10, "Discussion": 7},
            "20-30": {"Reading": 18, "Writing": 14, "Discussion": 9},
            "30-40": {"Reading": 22, "Writing": 16, "Discussion": 12},
            "40-50": {"Reading": 20, "Writing": 18, "Discussion": 15},
        },
        "peakActivity": {"time": "30-40", "action": "Reading"},
        "trends": {
            "Reading": "+15%",
            "Writing": "+22%",
            "Discussion": "+28%",
        }
    }


def get_mock_transition_data():
    """Return mock transition data."""
    return {
        "transitions": [
            {"from": "Reading", "to": "Writing", "count": 234, "probability": 0.45},
            {"from": "Writing", "to": "Discussion", "count": 189, "probability": 0.38},
            {"from": "Discussion", "to": "Reflection", "count": 156, "probability": 0.32},
            {"from": "Reading", "to": "Discussion", "count": 142, "probability": 0.28},
            {"from": "Writing", "to": "Reading", "count": 98, "probability": 0.22},
        ],
        "summary": {
            "totalTransitions": 1847,
            "uniqueStates": 5,
            "avgTransitionRate": 23.4,
        }
    }


# =========================
# API ENDPOINTS
# =========================

@app.route('/api/chat', methods=['POST'])
def chat():
    """Handle chat messages and return AI responses."""
    global chatbot

    try:
        data = request.get_json()
        message = data.get('message', '')

        if not message:
            return jsonify({"error": "No message provided"}), 400

        logger.info(f"Received chat message: {message[:50]}...")

        # Try to use the chatbot if available
        if chatbot:
            try:
                response = chatbot.ask(message)
                return jsonify({"response": response})
            except Exception as e:
                logger.error(f"Chatbot error: {e}")
                # Fall back to mock response
                return jsonify({
                    "response": f"I received your message: '{message}'. The AI backend is being initialized."
                })
        else:
            # Mock response when chatbot is not available
            mock_responses = {
                "hello": "Hello! I'm your TemporLA AI assistant. Ask me about your behavioral data, patterns, or analytics.",
                "help": "I can help you with:\n- Action frequency analysis\n- Group comparisons\n- Temporal patterns\n- TNA transitions\n- ENA correlations\n\nJust ask me a question about your data!",
                "default": f"I understand you're asking about '{message}'. I'm ready to analyze your behavioral data. Try asking about action patterns, group differences, or temporal trends."
            }

            # Simple keyword matching for demo
            message_lower = message.lower()
            if any(word in message_lower for word in ["hello", "hi", "hey"]):
                response = mock_responses["hello"]
            elif any(word in message_lower for word in ["help", "what can", "how to"]):
                response = mock_responses["help"]
            else:
                response = mock_responses["default"]

            return jsonify({"response": response})

    except Exception as e:
        logger.error(f"Chat endpoint error: {e}")
        return jsonify({"error": str(e)}), 500


@app.route('/api/chat/stream', methods=['POST'])
def chat_stream():
    """Handle chat messages and return a streaming AI response."""
    global chatbot

    try:
        data = request.get_json()
        message = data.get('message', '')

        if not message:
            return jsonify({"error": "No message provided"}), 400

        logger.info(f"Received streaming chat request: {message[:50]}...")

        if not chatbot:
            return jsonify({"error": "Chatbot not initialized"}), 500

        def generate():
            try:
                for chunk in chatbot.ask_stream(message):
                    # SSE format: data: {content}\n\n
                    # We encode special characters to ensure valid JSON-like payload if needed,
                    # but for simple text streaming, data: text is fine.
                    # To be safe with newlines, we can JSON encode the chunk.
                    yield f"data: {json.dumps({'chunk': chunk})}\n\n"
            except Exception as e:
                logger.error(f"Streaming error: {e}")
                yield f"data: {json.dumps({'error': str(e)})}\n\n"

        from flask import Response
        return Response(generate(), mimetype='text/event-stream')

    except Exception as e:
        logger.error(f"Chat stream endpoint error: {e}")
        return jsonify({"error": str(e)}), 500


@app.route('/api/analytics', methods=['GET'])
def get_analytics():
    """Get dashboard analytics summary."""
    try:
        # Try to get real data from chatbot
        if chatbot and chatbot.data:
            rows = chatbot.data.get("raw_rows", [])
            if rows:
                import pandas as pd
                df = pd.DataFrame(rows)
                behavior_col = "action" if "action" in df.columns else "behavior"

                # Calculate real analytics
                total_events = len(df)
                top_action = df[behavior_col].mode().iloc[0] if not df[behavior_col].empty else "N/A"

                groups = [g for g in df["group"].unique() if g != "ALL"]
                most_active_group = "N/A"
                if groups:
                    group_counts = df[df["group"] != "ALL"].groupby("group").size()
                    most_active_group = group_counts.idxmax() if not group_counts.empty else "N/A"

                # Generate key insight
                key_insight = f"Most common action is '{top_action}' with {df[behavior_col].value_counts().iloc[0] if not df[behavior_col].empty else 0} occurrences."

                return jsonify({
                    "totalEvents": total_events,
                    "topAction": top_action,
                    "mostActiveGroup": most_active_group,
                    "keyInsight": key_insight
                })

        # Fall back to mock data
        return jsonify(get_mock_analytics())

    except Exception as e:
        logger.error(f"Analytics endpoint error: {e}")
        return jsonify(get_mock_analytics())


@app.route('/api/ena', methods=['GET'])
def get_ena():
    """Get ENA (Epistemic Network Analysis) data."""
    try:
        if chatbot and chatbot.data:
            ena_groups = chatbot.data.get("ena_groups", {})
            if ena_groups:
                return jsonify({
                    "groups": ena_groups,
                    "source": "combined.json"
                })

        return jsonify(get_mock_ena_data())

    except Exception as e:
        logger.error(f"ENA endpoint error: {e}")
        return jsonify(get_mock_ena_data())


@app.route('/api/temporal', methods=['GET'])
def get_temporal():
    """Get temporal analysis data."""
    try:
        if chatbot and chatbot.data:
            temporal = chatbot.data.get("temporal", {})
            if temporal:
                return jsonify(temporal)

        return jsonify(get_mock_temporal_data())

    except Exception as e:
        logger.error(f"Temporal endpoint error: {e}")
        return jsonify(get_mock_temporal_data())


@app.route('/api/transitions', methods=['GET'])
def get_transitions():
    """Get transition analysis data."""
    try:
        # Try to load TNA data
        tna_path = "data/raw/tna.md"
        if os.path.exists(tna_path):
            tna_data = []
            with open(tna_path, "r") as f:
                lines = [l.strip() for l in f if l.strip() and not l.strip().startswith("|:") and not l.strip().startswith("|--")]

            for line in lines:
                parts = [p.strip() for p in line.strip("|").split("|")]
                if len(parts) == 3 and parts[0] != "from_action":
                    try:
                        tna_data.append({
                            "from": parts[0],
                            "to": parts[1],
                            "probability": float(parts[2])
                        })
                    except ValueError:
                        continue

            if tna_data:
                return jsonify({
                    "transitions": tna_data,
                    "source": "tna.md"
                })

        return jsonify(get_mock_transition_data())

    except Exception as e:
        logger.error(f"Transitions endpoint error: {e}")
        return jsonify(get_mock_transition_data())


@app.route('/api/story', methods=['POST'])
def generate_story():
    """Generate a narrative story summary."""
    global chatbot

    try:
        data = request.get_json()
        t_start = data.get('t_start')
        t_end = data.get('t_end')

        if not chatbot:
            return jsonify({"error": "Chatbot not initialized"}), 500

        story = chatbot.generate_story_summary(t_start=t_start, t_end=t_end)
        return jsonify({"story": story})

    except Exception as e:
        logger.error(f"Story generation error: {e}")
        return jsonify({"error": str(e)}), 500


@app.route('/api/health', methods=['GET'])
def health_check():
    """Health check endpoint."""
    return jsonify({
        "status": "healthy",
        "chatbot_initialized": chatbot is not None
    })


# =========================
# MAIN
# =========================

if __name__ == '__main__':
    # Initialize chatbot on startup
    init_chatbot()

    # Run Flask server
    port = int(os.getenv('FLASK_PORT', 8000))
    logger.info(f"Starting TemporLA server on port {port}")

    app.run(
        host='0.0.0.0',
        port=port,
        debug=os.getenv('FLASK_DEBUG', 'False').lower() == 'true'
    )
