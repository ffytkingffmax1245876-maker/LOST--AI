from flask import Flask, request, jsonify, render_template_string, session

app = Flask(__name__)
app.secret_key = "lost-ai-manab-secret"

HTML = """
<!DOCTYPE html>
<html>
<head>
<meta name="viewport" content="width=device-width, initial-scale=1">
<title>LOST AI</title>
<style>
*{box-sizing:border-box}
body{
 margin:0;background:#080d19;color:white;
 font-family:Arial;height:100vh;
 display:flex;flex-direction:column;
}
header{
 padding:18px;background:#111c30;
 text-align:center;border-bottom:1px solid #00d9ff;
}
header h2{margin:0;color:#00d9ff}
header p{margin:6px;font-size:12px;color:#aaa}
#chat{
 flex:1;overflow-y:auto;padding:15px;
}
.msg{
 padding:12px 15px;margin:12px 0;
 border-radius:15px;max-width:85%;
 line-height:1.5;white-space:pre-wrap;
}
.user{background:#075b82;margin-left:auto}
.bot{background:#17243a;margin-right:auto}
footer{
 display:flex;padding:12px;background:#111c30;
 gap:7px;
}
input{
 flex:1;min-width:0;padding:13px;
 border-radius:25px;border:1px solid #00d9ff;
 background:#080d19;color:white;
}
button{
 border:0;border-radius:25px;
 padding:12px;background:#00d9ff;
 font-weight:bold;
}
</style>
</head>
<body>

<header>
<h2>🤖 LOST AI</h2>
<p>Created by Manab Rabha ❤️</p>
</header>

<div id="chat">
<div class="msg bot">
Hello Manab! ❤️
Main LOST AI hoon.
Mujhse Hindi, English ya Assamese mein baat karo!
</div>
</div>

<footer>
<input id="message" placeholder="Message LOST AI...">
<button onclick="send()">➤</button>
<button onclick="voice()">🎙️</button>
</footer>

<script>
const chat=document.getElementById("chat");
const input=document.getElementById("message");

function add(text,type){
 let div=document.createElement("div");
 div.className="msg "+type;
 div.textContent=text;
 chat.appendChild(div);
 chat.scrollTop=chat.scrollHeight;
}

async function send(){
 let message=input.value.trim();
 if(!message)return;

 add(message,"user");
 input.value="";

 try{
  let res=await fetch("/chat",{
   method:"POST",
   headers:{"Content-Type":"application/json"},
   body:JSON.stringify({message})
  });

  let data=await res.json();
  add(data.reply,"bot");
 }catch(e){
  add("Connection error. Server check karo.","bot");
 }
}

input.addEventListener("keydown",e=>{
 if(e.key==="Enter")send();
});

function voice(){
 const Speech=window.SpeechRecognition||
              window.webkitSpeechRecognition;

 if(!Speech){
  add("Voice input is not supported in this browser.","bot");
  return;
 }

 let rec=new Speech();
 rec.lang="hi-IN";
 rec.onresult=e=>{
  input.value=e.results[0][0].transcript;
  send();
 };
 rec.start();
}
</script>

</body>
</html>
"""

def get_reply(message):
    q = message.lower().strip()

    if any(x in q for x in [
        "who made you", "who created you",
        "tumko kisne banaya", "tumhe kisne banaya",
        "creator", "तुम्हें किसने बनाया",
        "तुमको किसने बनाया"
    ]):
        return """Mujhe Manab Rabha ne banaya hai! 👑❤️

Mere development mein ChatGPT (GPT-6) ne AI Development Assistant ke roop mein madad ki hai.

Main LOST AI hoon! 🤖

Created by: Manab Rabha
AI Development Assistant: ChatGPT (GPT-6)"""

    if any(x in q for x in ["hello", "hi", "hey", "namaste", "hii"]):
        return "Hello! ❤️ Main LOST AI hoon. Kaise madad kar sakta hoon?"

    if "your name" in q or "tumhara naam" in q or "naam kya" in q:
        return "Mera naam LOST AI hai! 🤖"

    if "how are you" in q or "kaise ho" in q:
        return "Main bilkul ready hoon! 😍 Aap kaise ho?"

    if "assamese" in q or "অসমীয়া" in q:
        return "নমস্কাৰ! মই LOST AI। আপোনাক কেনেকৈ সহায় কৰিব পাৰোঁ?"

    if "thank" in q or "dhanyawad" in q:
        return "You're welcome! ❤️ Main hamesha madad ke liye ready hoon."

    if "free fire" in q:
        return "Free Fire! 🎮 Main tumhari gaming settings aur gameplay tips mein madad kar sakta hoon."

    if "chatgpt" in q:
        return "ChatGPT (GPT-6) ne mere development mein madad ki hai. ❤️"

    return """Main LOST AI hoon! ❤️

Abhi mera basic chat mode active hai.
Is version mein limited predefined replies hain.

Real AI conversation ke liye AI API connect karna hoga.

Manab Rabha × LOST AI 👑"""

@app.route("/")
def home():
    return render_template_string(HTML)

@app.route("/chat", methods=["POST"])
def chat():
    message = request.json.get("message", "")
    reply = get_reply(message)
    return jsonify({"reply": reply})

if __name__ == "__main__":
    app.run(host="0.0.0.0", port=5000)
