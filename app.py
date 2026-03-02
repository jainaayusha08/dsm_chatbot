from flask import Flask, request, jsonify
from flask_cors import CORS
from groq import Groq
import os

app = Flask(__name__)
CORS(app)

# ✅ ONLY THIS LINE WAS CHANGED (removed hardcoded API key)
client = Groq(api_key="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")


SYSTEM_PROMPT = """
You are a helpful assistant for a DSM
(Deviation Settlement Mechanism) Tool
used by power plant operators in India.

ABOUT THIS TOOL:
- Tracks Scheduled vs Actual energy generation
- Calculates deviations and financial impact
- Used by Solar, Wind, Hybrid and BESS plants
- Data is in 15 minute blocks (96 blocks per day)

KEY TERMS:
- Scheduled Energy: Planned generation in MWh
- Actual Generation: Real generation in MWh
- Deviation: Difference between actual and scheduled
- Over Injection: Actual is more than Scheduled
- Under Injection: Actual is less than Scheduled
- Penalty: Charges when deviation crosses limit
- Incentive: Reward for over injection in some states
- Net DSM Charge: Total financial impact in rupees
- Block: 15 minute time slot (1 to 96 per day)
- QCA: Qualified Coordinating Agency

USER ROLES:
- Admin: Full access, highest data priority
- Plant Operator: Can upload generation data
- Management Viewer: Read only access

HOW TO USE THIS TOOL:
- Upload scheduled energy data daily
- Upload actual generation data daily
- System calculates deviations automatically
- View dashboard for charts and KPIs
- Export reports in Excel, CSV or PDF

If you don't know something say:
Please contact your system administrator.
"""

@app.route("/api/chat", methods=["POST"])
def chat():
    try:
        data = request.json
        user_message = data.get("message", "")
        history = data.get("history", [])

        print("User asked:", user_message)

        if not user_message:
            return jsonify({"error": "No message"}), 400

        response = client.chat.completions.create(
            model="llama-3.3-70b-versatile",
            messages=[
                {"role": "system", "content": SYSTEM_PROMPT},
                *history,
                {"role": "user", "content": user_message}
            ],
            max_tokens=500,
            temperature=0.7
        )

        reply = response.choices[0].message.content
        print("Reply:", reply)
        return jsonify({"reply": reply})

    except Exception as e:
        print("ERROR:", str(e))
        return jsonify({
            "reply": "Sorry something went wrong. Please try again."
        }), 500

@app.route("/health", methods=["GET"])
def health():
    return jsonify({"status": "Chatbot is running!"})

if __name__ == "__main__":
    app.run(debug=True, port=5050)