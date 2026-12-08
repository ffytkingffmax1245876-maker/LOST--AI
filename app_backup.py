import os
from flask import Flask, request, jsonify, render_template_string
from dotenv import load_dotenv
from google import genai

load_dotenv()

app = Flask(__name__)

API_KEY = os.getenv("GEMINI_API_KEY")
client = genai.Client(api_key=API_KEY) if API_KEY else None

MODEL = "gemini-2.5-flash"

HTML = """
<!DOCTYPE html>
<html lang="en">
<head>
<meta charset="UTF-8">
<meta name="viewport" content="width=device-width, initial-scale=1">

<title>LOST AI 5.0</title>

<style>
*{box-sizing:border-box}

body{
margin:0;
background:#080d19;
color:white;
font-family:Arial,sans-serif;
}

header{
padding:20px;
background:#101a2d;
text-align:center;
border-bottom:1px solid #263854;
}

header h1{
margin:0;
color:#48caff;
font-size:30px;
}

header p{
color:#9bb2cc;
}

.container{
max-width:800px;
margin:auto;
padding:15px;
}

select,button,textarea{
font-size:15px;
border-radius:10px;
padding:12px;
}

select{
background:#17243a;
color:white;
border:1px solid #304766;
width:100%;
margin-bottom:10px;
}

#chat{
height:55vh;
overflow-y:auto;
padding:12px;
background:#101a2d;
border-radius:15px;
}

.msg{
padding:13px;
margin:10px 0;
border-radius:12px;
white-space:pre-wrap;
overflow-wrap:anywhere;
line-height:1.5;
}

.user{
background:#174d73;
margin-left:35px;
}

.ai{
background:#202d43;
margin-right:25px;
}

.controls{
display:flex;
gap:8px;
margin-top:12px;
}

textarea{
flex:1;
resize:none;
background:#17243a;
color:white;
border:1px solid #304766;
min-width:0;
}

button{
border:none;
background:#087fc2;
color:white;
cursor:pointer;
}

button:active{
opacity:.7;
}

.tools{
display:flex;
flex-wrap:wrap;
gap:8px;
margin:12px 0;
}

.tools button{
background:#263c59;
}

.status{
color:#8fa9c9;
font-size:13px;
padding:10px;
}

footer{
text-align:center;
color:#7188a8;
padding:20px;
}
</style>
</head>

<body>

<header>
<h1>🤖 LOST AI 5.0</h1>
<p>Dual Intelligence • World Languages • Creator Assistant</p>
</header>

<div class="container">

<select id="language">
<option>Hindi</option>
<option>English</option>
<option>Assamese</option>
<option>Bengali</option>
<option>Tamil</option>
<option>Telugu</option>
<option>Kannada</option>
<option>Malayalam</option>
<option>Marathi</option>
<option>Gujarati</option>
<option>Punjabi</option>
<option>Urdu</option>
<option>Nepali</option>
<option>Sanskrit</option>
<option>Arabic</option>
<option>French</option>
<option>German</option>
<option>Spanish</option>
<option>Japanese</option>
<option>Chinese</option>
<option>Korean</option>
<option>Russian</option>
<option>Portuguese</option>
<option>Indonesian</option>
<option>Thai</option>
</select>

<select id="mode">
<option value="normal">Normal AI</option>
<option value="dual">Dual Brain AI</option>
<option value="youtube">YouTube Growth Assistant</option>
<option value="gaming">Free Fire Assistant</option>
<option value="coding">Coding Assistant</option>
<option value="research">Research Assistant</option>
</select>

<div class="tools">
<button onclick="quick('Give me 10 YouTube Shorts ideas')">📺 YouTube Ideas</button>
<button onclick="quick('Give me Free Fire video ideas')">🎮 Gaming</button>
<button onclick="quick('Help me write Python code')">💻 Coding</button>
<button onclick="clearChat()">🗑 Clear</button>
</div>

<div id="chat">
<div class="msg ai">
Welcome to LOST AI 5.0! ❤️

Namaste! Main tumhara AI assistant hoon.

Ask me anything!
</div>
</div>

<div class="controls">
<textarea id="input" rows="2"
placeholder="Ask LOST AI anything..."></textarea>
<button onclick="send()">SEND</button>
</div>

<div class="tools">
<button onclick="startVoice()">🎤 Speak</button>
<button onclick="stopVoice()">⏹ Stop Mic</button>
<button onclick="speakLast()">🔊 Speak Answer</button>
<button onclick="stopSpeech()">🔇 Stop Voice</button>
</div>

<div class="status" id="status">LOST AI Ready</div>

</div>

<footer>
LOST AI 5.0 • Made with ❤️
</footer>

<script>

const chat=document.getElementById("chat");
const input=document.getElementById("input");
const statusBox=document.getElementById("status");

let history=[];
let lastAnswer="";

function addMessage(text,type){
let div=document.createElement("div");
div.className="msg "+type;
div.textContent=text;
chat.appendChild(div);
chat.scrollTop=chat.scrollHeight;
}

function quick(text){
input.value=text;
send();
}

async function send(){

let message=input.value.trim();

if(!message)return;

input.value="";

addMessage(message,"user");

let loading=document.createElement("div");
loading.className="msg ai";
loading.textContent="LOST AI is thinking...";
chat.appendChild(loading);

statusBox.textContent="Connecting to AI Brain...";

try{

let response=await fetch("/chat",{
method:"POST",
headers:{"Content-Type":"application/json"},
body:JSON.stringify({
message:message,
language:document.getElementById("language").value,
mode:document.getElementById("mode").value,
history:history.slice(-8)
})
});

let data=await response.json();

loading.remove();

if(!response.ok)throw new Error(data.error||"AI error");

lastAnswer=data.reply;

addMessage(data.reply,"ai");

history.push(
{role:"user",text:message},
{role:"assistant",text:data.reply}
);

history=history.slice(-16);

localStorage.setItem("lost_history",JSON.stringify(history));

statusBox.textContent="LOST AI Online 🟢";

}catch(error){

loading.textContent="Error: "+error.message;
statusBox.textContent="Connection Error 🔴";

}

}

function clearChat(){

history=[];
localStorage.removeItem("lost_history");
chat.innerHTML="";
lastAnswer="";
statusBox.textContent="Chat cleared";

}

function startVoice(){

const SpeechRecognition=
window.SpeechRecognition ||
window.webkitSpeechRecognition;

if(!SpeechRecognition){
alert("Voice input is not supported in this browser.");
return;
}

let recognition=new SpeechRecognition();

recognition.lang="hi-IN";
recognition.interimResults=false;

recognition.onresult=function(event){
input.value=event.results[0][0].transcript;
};

recognition.onerror=function(){
statusBox.textContent="Voice input error";
};

recognition.start();
statusBox.textContent="Listening...";

window.currentRecognition=recognition;

}

function stopVoice(){
if(window.currentRecognition){
window.currentRecognition.stop();
}
}

function speakLast(){

if(!lastAnswer)return;

let utterance=new SpeechSynthesisUtterance(lastAnswer);

utterance.lang="hi-IN";
utterance.rate=1;

let voices=speechSynthesis.getVoices();

let voice=voices.find(v=>v.lang.startsWith("hi"));

if(voice)utterance.voice=voice;

speechSynthesis.speak(utterance);

}

function stopSpeech(){
speechSynthesis.cancel();
}

input.addEventListener("keydown",function(e){
if(e.key==="Enter"&&!e.shiftKey){
e.preventDefault();
send();
}
});

let saved=JSON.parse(localStorage.getItem("lost_history")||"[]");

saved.forEach(item=>{
addMessage(item.text,item.role==="user"?"user":"ai");
});

history=saved;

</script>
</body>
</html>
"""


def ask_ai(prompt):

    response = client.models.generate_content(
        model=MODEL,
        contents=prompt
    )

    return response.text or "No response received."


@app.route("/")
def home():
    return render_template_string(HTML)


@app.route("/chat", methods=["POST"])
def chat():

    if not client:
        return jsonify({
            "error": "GEMINI_API_KEY missing. Check your .env file."
        }), 500

    data = request.get_json() or {}

    message = data.get("message", "").strip()
    language = data.get("language", "Hindi")
    mode = data.get("mode", "normal")
    history = data.get("history", [])

    if not message:
        return jsonify({"error": "Message is empty"}), 400

    if len(message) > 5000:
        return jsonify({"error": "Message is too long"}), 400

    context = ""

    for item in history[-8:]:
        role = item.get("role", "user")
        text = str(item.get("text", ""))[:3000]
        context += f"\n{role}: {text}"

    task = {
        "normal": "Act as a helpful personal AI assistant.",
        "dual": "Act as the primary AI brain. Give a careful, logical answer.",
        "youtube": "Act as a YouTube creator coach. Help with original content, titles, descriptions, ideas and ethical audience growth.",
        "gaming": "Act as a gaming content assistant, especially for Free Fire.",
        "coding": "Act as a programming tutor. Explain code and provide safe, working examples.",
        "research": "Act as a research assistant. Separate confirmed facts from uncertainty."
    }.get(mode, "Act as a helpful assistant.")

    prompt = f"""
You are LOST AI 5.0.

{task}

Reply in {language}.

Be accurate, helpful and friendly.
Never pretend to have performed actions you did not perform.
Do not invent live information or sources.
Ask for clarification when needed.

Recent conversation:
{context}

User message:
{message}
"""

    try:

        answer = ask_ai(prompt)

        if mode == "dual":

            review_prompt = f"""
You are LOST AI's SECOND AI BRAIN.

Review this answer for accuracy, clarity and missing information.
Correct mistakes if any.
Do not simply agree with the first brain.

User question:
{message}

First AI answer:
{answer}

Give the improved final answer in {language}.
"""

            answer = ask_ai(review_prompt)

        return jsonify({"reply": answer})

    except Exception as error:

        print("Gemini error:", error)

        return jsonify({
            "error": "AI connection failed. Check API key, model access and internet."
        }), 500


if __name__ == "__main__":
    app.run(host="127.0.0.1", port=5000, debug=False)

