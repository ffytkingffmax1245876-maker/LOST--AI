from pathlib import Path

app_path = Path("app.py")
html_path = Path("android/app/src/main/assets/index.html")

app = app_path.read_text()
html = html_path.read_text()

# 1. Public Supabase configuration endpoint
route_marker = '@app.route("/chat", methods=["OPTIONS"])'
route_code = '''@app.route("/supabase-config", methods=["GET"])
def supabase_config():
    key = os.getenv("SUPABASE_ANON_KEY", "")
    url = os.getenv("SUPABASE_URL", "")
    if not url or not key.startswith("sb_publishable_"):
        return jsonify({"error": "Supabase public configuration missing"}), 503
    return jsonify({"url": url, "key": key})


'''

if "def supabase_config():" not in app:
    if route_marker not in app:
        raise SystemExit("ERROR: app.py route marker not found")
    app = app.replace(route_marker, route_code + route_marker, 1)

# 2. Cloud memory JavaScript
marker = "function changeLanguage(){"
cloud_code = r'''
// ===== SUPABASE CLOUD CHAT MEMORY =====
let supabaseClient = null;
let cloudUserId = null;

function loadSupabaseSDK(){
  return new Promise((resolve,reject)=>{
    if(window.supabase){resolve();return}
    const script=document.createElement('script');
    script.src='https://cdn.jsdelivr.net/npm/@supabase/supabase-js@2';
    script.onload=resolve;
    script.onerror=()=>reject(new Error('Supabase SDK load failed'));
    document.head.appendChild(script);
  });
}

async function initCloudMemory(){
  try {
    const response=await fetch(API_BASE+'/supabase-config');
    if(!response.ok) throw new Error('Supabase configuration unavailable');
    const config=await response.json();

    await loadSupabaseSDK();
    supabaseClient=window.supabase.createClient(config.url,config.key);

    let {data:{session},error}=await supabaseClient.auth.getSession();
    if(error) throw error;

    if(!session){
      const result=await supabaseClient.auth.signInAnonymously();
      if(result.error) throw result.error;
      session=result.data.session;
    }

    cloudUserId=session.user.id;

    const result=await supabaseClient
      .from('chat_memory')
      .select('role,content,created_at')
      .order('created_at',{ascending:false})
      .limit(12);

    if(result.error) throw result.error;

    if(result.data && result.data.length){
      chatHistory.length=0;
      messages.innerHTML='';
      result.data.reverse().forEach(item=>{
        if(!['user','model'].includes(item.role)) return;
        const entry={role:item.role,text:String(item.content).slice(0,2000)};
        chatHistory.push(entry);
        add(entry.text,entry.role==='user'?'user':'bot');
      });
      saveChatHistory();
      log('Cloud chat history restored');
    } else {
      log('Cloud memory ready');
    }
  } catch(e) {
    log('Cloud memory unavailable; local history remains active');
    console.warn('Cloud memory:',e);
  }
}

async function saveCloudMessage(role,content){
  if(!supabaseClient || !cloudUserId) return;
  const {error}=await supabaseClient.from('chat_memory').insert({
    user_id:cloudUserId,
    role:role,
    content:String(content).slice(0,2000)
  });
  if(error) throw error;
}

async function clearCloudHistory(){
  await cloudReady;
  if(!supabaseClient || !cloudUserId) return;
  const {error}=await supabaseClient
    .from('chat_memory')
    .delete()
    .eq('user_id',cloudUserId);
  if(error) throw error;
  log('Cloud chat history cleared');
}

let cloudReady=initCloudMemory();
// ===== END SUPABASE CLOUD CHAT MEMORY =====

'''

if "function initCloudMemory()" not in html:
    if marker not in html:
        raise SystemExit("ERROR: frontend insertion marker not found")
    html = html.replace(marker, cloud_code + marker, 1)

# 3. Make sendMessage wait for cloud restore
old = "  input.value='';\n  add(text,'user');"
new = "  await cloudReady;\n  input.value='';\n  add(text,'user');"
if old in html:
    html = html.replace(old,new,1)

# 4. Save both messages to cloud after local save
old = "    saveChatHistory();\n\n    speak(data.reply);"
new = """    saveChatHistory();

    try {
      await saveCloudMessage('user',text);
      await saveCloudMessage('model',data.reply);
    } catch(cloudError) {
      log('Cloud save failed; local history is محفوظ');
      console.warn(cloudError);
    }

    speak(data.reply);"""
if old in html:
    html = html.replace(old,new,1)

# 5. Clear local and cloud history
start = html.find("function clearChat(){")
end = html.find("\nrestoreChatHistory();",start)
if start == -1 or end == -1:
    raise SystemExit("ERROR: clearChat function not found")

html = html[:start] + '''function clearChat(){
  chatHistory.length = 0;
  try {
    localStorage.removeItem(CHAT_STORAGE_KEY);
  } catch(e) {}
  messages.innerHTML = '';
  add('Namaste! Main LOST AI hoon. Hindi, English ya Assamese mein mujhse baat karo.', 'bot');
  clearCloudHistory().catch(e=>log('Cloud clear failed; check connection'));
  log('Local chat history cleared');
}''' + html[end:]

app_path.write_text(app)
html_path.write_text(html)

print("SUCCESS: Supabase cloud memory integration added.")
print("Local history is preserved as fallback.")
