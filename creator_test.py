from flask import Flask, request, render_template_string

app = Flask(__name__)

HTML = """
<!DOCTYPE html>
<html>
<head>
<title>LOST AI</title>
<meta name="viewport" content="width=device-width, initial-scale=1">
<style>
body {
 background:#080d19;
 color:white;
 font-family:Arial;
 text-align:center;
 padding:25px;
}
.box {
 background:#151e30;
 padding:25px;
 border-radius:20px;
 margin-top:50px;
}
input {
 padding:14px;
 width:90%;
 border-radius:10px;
 border:none;
}
button {
 padding:13px 25px;
 margin-top:15px;
 background:#00d9ff;
 border:0;
 border-radius:10px;
 font-weight:bold;
}
#answer {
 margin-top:25px;
 line-height:1.7;
}
</style>
</head>
<body>
<div class="box">
<h1>🤖 LOST AI</h1>
<p>Created by Manab Rabha ❤️</p>

<input id="question" placeholder="Ask LOST AI anything...">
<br>
<button onclick="ask()">ASK LOST AI</button>

<div id="answer"></div>
</div>

<script>
async function ask() {
 let q = document.getElementById("question").value;

 let r = await fetch("/ask", {
  method:"POST",
  headers:{"Content-Type":"application/json"},
  body:JSON.stringify({question:q})
 });

 let data = await r.json();
 document.getElementById("answer").innerText=data.answer;
}
</script>
</body>
</html>
"""

@app.route("/")
def home():
    return render_template_string(HTML)

@app.route("/ask", methods=["POST"])
def ask():
    q = request.json.get("question", "").lower()

    if any(x in q for x in ["who made you", "who created you",
                            "tumko kisne banaya", "tumhe kisne banaya",
                            "creator", "तुम्हें किसने बनाया",
                            "तुमको किसने बनाया"]):

        answer = """मुझे Manab Rabha ने बनाया है! 👑❤️

मेरे डेवलपमेंट में ChatGPT (GPT-6) ने AI Development Assistant के रूप में सहायता की है।

मेरा नाम LOST AI है। 🤖

Created by: Manab Rabha
AI Development Assistant: ChatGPT (GPT-6)

LOST AI — Two Minds, One Vision! 🔥"""

    else:
        answer = "Hello! Main LOST AI hoon. ❤️ Manab Rabha ne mujhe banaya hai!"

    return {"answer":answer}

if __name__ == "__main__":
    app.run(host="0.0.0.0", port=5001)
