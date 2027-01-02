from flask import Flask, request, render_template_string
import urllib.request
import json
import os

app = Flask(__name__)
API_KEY = os.environ.get("GROQ_API_KEY", "")

def ask_ai(prompt):
    if not API_KEY:
        return "⚠️ Missing GROQ_API_KEY! Add it in Render Environment Variables."
    url = "https://" + "api." + "api." + "groq.com" + "/openai/v1/chat/completions"
    payload = json.dumps({
        "model": "llama-3.3-70b-versatile",
        "messages": [{"role": "user", "content": prompt}]
    }).encode("utf-8")
    req = urllib.request.Request(
        url,
        data=payload,
        headers={
            "Content-Type": "application/json",
            "Authorization": f"Bearer {API_KEY}",
            "User-Agent": "AustinAI/1.0"
        }
    )
    try:
        with urllib.request.urlopen(req, timeout=15) as res:
            data = json.loads(res.read().decode("utf-8"))
            return data["choices"][0]["message"]["content"]
    except Exception as e:
        return f"Error talking to AI: {e}"

HTML = """
<!DOCTYPE html>
<html>
<head>
    <title>AustinAI</title>
    <meta name="viewport" content="width=device-width, initial-scale=1">
    <style>
        body { font-family: system-ui, sans-serif; background: #0b0f19; color: #f1f5f9; max-width: 680px; margin: 30px auto; padding: 20px; }
        h1 { color: #38bdf8; text-align: center; }
        .chat-box { background: #1e293b; padding: 20px; border-radius: 14px; min-height: 120px; white-space: pre-wrap; line-height: 1.6; margin-bottom: 20px; }
        form { display: flex; gap: 10px; }
        input { flex: 1; padding: 14px; border-radius: 10px; border: 1px solid #334155; background: #1e293b; color: white; font-size: 16px; }
        button { padding: 14px 22px; border-radius: 10px; border: none; background: #3b82f6; color: white; font-weight: bold; font-size: 16px; cursor: pointer; }
    </style>
</head>
<body>
    <h1>✨ AustinAI</h1>
    {% if question %}
    <div class="chat-box"><strong>You:</strong> {{ question }}\n\n<strong>AustinAI:</strong>\n{{ answer }}</div>
    {% else %}
    <div class="chat-box" style="color:#94a3b8;">Ask AustinAI anything—coding help, science, math, or ideas!</div>
    {% endif %}
    <form method="POST">
        <input type="text" name="prompt" placeholder="Message AustinAI..." required autofocus>
        <button type="submit">Send</button>
    </form>
</body>
</html>
"""

@app.route("/", methods=["GET", "POST"])
def chat():
    question, answer = "", ""
    if request.method == "POST":
        question = request.form.get("prompt", "").strip()
        if question:
            answer = ask_ai(question)
    return render_template_string(HTML, question=question, answer=answer)

if __name__ == "__main__":
    app.run(host="0.0.0.0", port=5000)
