from dotenv import load_dotenv
load_dotenv()

from flask import Flask, request, jsonify
from openai import OpenAI
import os

# c创建基础客户端
app = Flask(__name__)
client = OpenAI(
    base_url=os.getenv("OPENAI_BASE_URL", "https://api.deepseek.com"),
)

@app.route("/chat", methods=["POST"])
def chat():
    user_input = request.json.get("message")

    if not user_input:
        return jsonify({"error": "No input provided"}), 400

    try:
        response = client.chat.completions.create(
            model=os.getenv("MODEL_NAME", "deepseek-chat"),
            messages=[
                {"role": "system", "content": "You are a helpful assistant."},
                {"role": "user", "content": user_input}
            ]
        )

        answer = response.choices[0].message.content.strip()
        return jsonify({"response": answer})

    except Exception as e:
        return jsonify({"error": str(e)}), 500

if __name__ == "__main__":
    app.run(debug=True)
