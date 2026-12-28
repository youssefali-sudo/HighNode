const $ = (id) => document.getElementById(id);
const state = { chats: [], activeId: null, apiUrl: "http://127.0.0.1:8000", apiKey: "", busy: false };
const safeTitle = (s) => s.trim().replace(/\s+/g, " ").slice(0, 42) || "محادثة جديدة";
function makeId(){ return Date.now().toString(36)+Math.random().toString(36).slice(2,7); }
function current(){ return state.chats.find(c=>c.id===state.activeId); }
function saveChats(){ try{localStorage.setItem("supy-ai-chat-history-v1",JSON.stringify(state.chats.slice(0,40)));}catch{} }
function loadChats(){ try{const v=JSON.parse(localStorage.getItem("supy-ai-chat-history-v1")||"[]");if(Array.isArray(v))state.chats=v.filter(c=>c&&typeof c.id==="string"&&Array.isArray(c.messages)).slice(0,40);}catch{} }
function renderHistory(){
 const nav=$("history");nav.replaceChildren();
 for(const chat of state.chats){
  const b=document.createElement("button");b.className="history-item"+(chat.id===state.activeId?" active":"");b.textContent=chat.title;b.title=chat.title;b.onclick=()=>selectChat(chat.id);nav.append(b);
 }
}
function appendMessage(role,text,kind=""){
 const row=document.createElement("div");row.className="message "+(role==="user"?"user":"assistant")+(kind?" "+kind:"");
 const avatar=document.createElement("div");avatar.className="avatar";avatar.textContent=role==="user"?"أ":"S";
 const bubble=document.createElement("div");bubble.className="bubble";bubble.textContent=text;
 row.append(avatar,bubble);$("messages").append(row);$("conversation").scrollTop=$("conversation").scrollHeight;return row;
}
function appendSources(sources){const wrap=document.createElement("div");wrap.className="source-list";const heading=document.createElement("strong");heading.textContent="مصادر البحث";wrap.append(heading);for(const source of sources.slice(0,5)){if(typeof source.url!=="string"||!source.url.startsWith("https://"))continue;const link=document.createElement("a");link.href=source.url;link.target="_blank";link.rel="noopener noreferrer";link.textContent=source.title||source.url;wrap.append(link);} $("messages").append(wrap);}
function renderChat(){
 const chat=current();$("messages").replaceChildren();$("welcome").classList.toggle("hidden",!!(chat&&chat.messages.length));
 if(chat) for(const m of chat.messages)appendMessage(m.role,m.content,m.error?"error":m.provider==="openai-auxiliary"?"auxiliary":"");

 renderHistory();
}
function newChat(){
 const chat={id:makeId(),title:"محادثة جديدة",messages:[]};state.chats.unshift(chat);state.activeId=chat.id;saveChats();renderChat();$("prompt").focus();closeSidebar();
}
function selectChat(id){state.activeId=id;renderChat();closeSidebar();}
function closeSidebar(){$("sidebar").classList.remove("open");$("scrim").classList.remove("show");}
function openSettings(){ $("apiUrl").value=state.apiUrl;$("apiKey").value=state.apiKey;$("settingsDialog").showModal(); }
function saveSettings(){state.apiUrl=$("apiUrl").value.trim().replace(/\/+$/,"");state.apiKey=$("apiKey").value.trim();$("settingsDialog").close();}
function addSuggestionHandlers(){document.querySelectorAll("[data-prompt]").forEach(b=>b.addEventListener("click",()=>{$("prompt").value=b.dataset.prompt;$("prompt").focus();resizeInput();}));}
function resizeInput(){const el=$("prompt");el.style.height="auto";el.style.height=Math.min(el.scrollHeight,180)+"px";}
async function sendMessage(text){
 if(state.busy||!text.trim())return;
 const useAuxiliary=$("auxiliaryHelper").checked;
 if(!state.apiKey&&!useAuxiliary){openSettings();return;}
 let chat=current();if(!chat){newChat();chat=current();}
 chat.messages.push({role:"user",content:text});if(chat.title==="محادثة جديدة")chat.title=safeTitle(text);
 renderChat();state.busy=true;$("sendBtn").disabled=true;
 const pending=appendMessage("assistant","يجرب نواة SUPY الأساسية…","typing");
 try{
  let answer="",provider="supy-core",coreError=null,data=null;
  if(state.apiKey&&state.apiUrl){
   try{
    const response=await fetch(state.apiUrl+"/v1/chat/completions",{method:"POST",headers:{"Content-Type":"application/json","Authorization":"Bearer "+state.apiKey},body:JSON.stringify({messages:chat.messages.map(({role,content})=>({role,content})),max_tokens:512,temperature:0.7,top_p:0.9,web_search:$("webSearch").checked})});
    data=await response.json().catch(()=>({}));
    if(!response.ok)throw new Error(data.detail||"تعذر الاتصال بنواة SUPY ("+response.status+")");
    answer=data.choices?.[0]?.message?.content;
    if(typeof answer!=="string"||!answer.trim())throw new Error("استجابة نواة SUPY غير صالحة");
   }catch(err){coreError=err;}
  }else{coreError=new Error("لم يتم ضبط اتصال نواة SUPY الأساسية");}
  if(!answer&&useAuxiliary){
   pending.textContent="نواة SUPY غير متاحة؛ يجرب المساعد الإضافي…";
   const response=await fetch("/api/chat",{method:"POST",headers:{"Content-Type":"application/json"},body:JSON.stringify({messages:chat.messages.map(({role,content})=>({role,content}))})});
   const auxData=await response.json().catch(()=>({}));
   if(!response.ok)throw new Error(auxData.error==="openai_helper_disabled_until_access_controls_are_configured"?"المساعد الإضافي غير مفعّل بعد؛ يجب إعداد تسجيل دخول وحدود استخدام آمنة أولًا.":auxData.error||"تعذر الاتصال بالمساعد الإضافي ("+response.status+")");
   answer=auxData.choices?.[0]?.message?.content;
   if(typeof answer!=="string"||!answer.trim())throw new Error("استجابة المساعد الإضافي غير صالحة");
   provider="openai-auxiliary";
  }
  if(!answer)throw coreError||new Error("لم تصل إجابة من أي محرك");
  chat.messages.push({role:"assistant",content:answer,provider});pending.remove();
  appendMessage("assistant",(provider==="openai-auxiliary"?"[مساعد إضافي — OpenAI]\n":"")+answer,provider==="openai-auxiliary"?"auxiliary":"");
  if(provider==="supy-core"&&Array.isArray(data?.sources)&&data.sources.length)appendSources(data.sources);
  saveChats();renderHistory();
 }catch(err){pending.remove();appendMessage("assistant","تعذر إكمال الطلب: "+err.message,"error");}
 finally{state.busy=false;$("sendBtn").disabled=false;$("prompt").focus();}
}
$("composer").addEventListener("submit",e=>{e.preventDefault();const text=$("prompt").value;$("prompt").value="";resizeInput();sendMessage(text);});
$("prompt").addEventListener("keydown",e=>{if(e.key==="Enter"&&!e.shiftKey){e.preventDefault();$("composer").requestSubmit();}});
$("prompt").addEventListener("input",resizeInput);
$("newChat").onclick=newChat;$("openSettings").onclick=openSettings;$("topSettings").onclick=openSettings;
$("settingsForm").addEventListener("submit",e=>{if(e.submitter?.id==="saveSettings"){e.preventDefault();saveSettings();}});
$("openSidebar").onclick=()=>{$("sidebar").classList.add("open");$("scrim").classList.add("show");};
$("closeSidebar").onclick=closeSidebar;$("scrim").onclick=closeSidebar;
loadChats();if(state.chats.length){state.activeId=state.chats[0].id;}else{state.activeId=null;}
renderChat();addSuggestionHandlers();