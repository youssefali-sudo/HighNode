"""HighNode native Windows desktop client for the first-party HighNode API."""
import json, os, queue, threading, urllib.request, urllib.error
from pathlib import Path
import tkinter as tk
from tkinter import messagebox

BG="#090A0F"; PANEL="#171A22"; FG="#F0F3F7"; MUTED="#9AA5B4"; GREEN="#00F5A0"; CYAN="#00D9F5"

def config_path():
    p=Path(os.getenv("APPDATA",str(Path.home()))) / "HighNode"
    p.mkdir(parents=True,exist_ok=True)
    return p/"settings.json"

def load_config():
    try: return json.loads(config_path().read_text(encoding="utf-8"))
    except Exception: return {}

def api_url(base):
    from urllib.parse import urlparse
    base=base.strip().rstrip("/")
    u=urlparse(base)
    local=u.hostname in ("localhost","127.0.0.1","::1")
    if not u.netloc or (u.scheme!="https" and not (u.scheme=="http" and local)):
        raise ValueError("استخدم HTTPS أو HTTP مع localhost فقط.")
    return base

def request(base, token, path, payload=None, timeout=120):
    headers={"Accept":"application/json"}
    if token: headers["Authorization"]="Bearer "+token
    data=None
    if payload is not None:
        headers["Content-Type"]="application/json"
        data=json.dumps(payload,ensure_ascii=False).encode()
    req=urllib.request.Request(api_url(base)+path,data=data,headers=headers)
    try:
        with urllib.request.urlopen(req,timeout=timeout) as r: return json.loads(r.read(3_000_000))
    except urllib.error.HTTPError as e:
        raise RuntimeError(f"HTTP {e.code}: {e.read(2048).decode('utf-8','replace')}") from e
    except Exception as e: raise RuntimeError(f"تعذر الاتصال: {e}") from e

class App(tk.Tk):
    def __init__(self):
        super().__init__()
        self.title("HighNode — Windows Desktop")
        self.geometry("1080x740"); self.minsize(780,540); self.configure(bg=BG)
        c=load_config(); self.base=c.get("api_base","http://127.0.0.1:8000")
        try:
            import keyring
            self.token=keyring.get_password("HighNode Desktop","api-token") or ""
        except Exception: self.token=""
        self.messages=[]; self.events=queue.Queue(); self.busy=False
        self.build(); self.after(100,self.drain); self.after(350,self.health)

    def btn(self,parent,text,fn,primary=False):
        return tk.Button(parent,text=text,command=fn,bg=GREEN if primary else "#252B36",
            fg=BG if primary else FG,activebackground="#34FFB7",activeforeground=BG,
            relief="flat",bd=0,cursor="hand2",font=("Segoe UI",10,"bold"),padx=14,pady=9)

    def build(self):
        side=tk.Frame(self,bg="#10131A",width=225); side.pack(side="right",fill="y"); side.pack_propagate(False)
        tk.Label(side,text="HighNode",bg="#10131A",fg=GREEN,font=("Segoe UI",23,"bold")).pack(anchor="e",padx=20,pady=(24,2))
        tk.Label(side,text="INDEPENDENT INTELLIGENCE",bg="#10131A",fg=MUTED,font=("Segoe UI",8,"bold")).pack(anchor="e",padx=20,pady=(0,25))
        self.btn(side,"＋ محادثة جديدة",self.new_chat,True).pack(fill="x",padx=14,pady=5)
        self.btn(side,"⚙ إعدادات المحرك",self.settings).pack(fill="x",padx=14,pady=5)
        tk.Label(side,text="المحادثة الحالية",bg="#10131A",fg=MUTED).pack(anchor="e",padx=18,pady=(24,8))
        tk.Label(side,text="الاتصال بمحرك HighNode الخاص بك",bg="#10131A",fg="#758193",wraplength=185,justify="right").pack(anchor="e",padx=18)
        self.status=tk.Label(side,text="● يفحص المحرك…",bg="#10131A",fg=MUTED,font=("Segoe UI",9)); self.status.pack(side="bottom",anchor="e",padx=18,pady=18)
        main=tk.Frame(self,bg=BG); main.pack(side="left",fill="both",expand=True)
        head=tk.Frame(main,bg=BG); head.pack(fill="x",padx=26,pady=20)
        tk.Label(head,text="مساعد HighNode الذكي",bg=BG,fg=FG,font=("Segoe UI",18,"bold")).pack(side="right")
        self.badge=tk.Label(head,text="ENGINE CHECKING",bg=PANEL,fg=MUTED,padx=12,pady=7); self.badge.pack(side="left")
        self.chat=tk.Text(main,bg=BG,fg=FG,insertbackground=GREEN,wrap="word",state="disabled",relief="flat",font=("Segoe UI",11),padx=18,pady=12)
        self.chat.pack(fill="both",expand=True,padx=20)
        self.chat.tag_config("user",foreground=CYAN,font=("Segoe UI",10,"bold"),justify="right")
        self.chat.tag_config("ai",foreground=GREEN,font=("Segoe UI",10,"bold"),justify="right")
        self.chat.tag_config("body",foreground=FG,justify="right",lmargin1=10,lmargin2=10,rmargin=10)
        self.chat.tag_config("note",foreground=MUTED,justify="center")
        self.web=tk.BooleanVar(value=False)
        tk.Checkbutton(main,text="بحث الإنترنت عبر خدمة HighNode المفعّلة على الخادم",variable=self.web,bg=BG,fg=MUTED,selectcolor=PANEL,activebackground=BG).pack(anchor="e",padx=30,pady=3)
        mode_row=tk.Frame(main,bg=BG); mode_row.pack(fill="x",padx=30,pady=3)
        tk.Label(mode_row,text="وضع الاستدلال",bg=BG,fg=MUTED).pack(side="right",padx=(8,4))
        self.mode=tk.StringVar(value="local")
        mode_menu=tk.OptionMenu(mode_row,self.mode,"local","auto","online")
        mode_menu.configure(bg=PANEL,fg=FG,activebackground="#26394C",activeforeground=FG,relief="flat",highlightthickness=0)
        mode_menu["menu"].configure(bg=PANEL,fg=FG)
        mode_menu.pack(side="right")
        self.remote_consent=tk.BooleanVar(value=False)
        tk.Checkbutton(main,text="أوافق على إرسال نص المحادثة إلى مزود خارجي عند الحاجة",variable=self.remote_consent,bg=BG,fg=MUTED,selectcolor=PANEL,activebackground=BG).pack(anchor="e",padx=30,pady=2)
        self.include_knowledge=tk.BooleanVar(value=False)
        tk.Checkbutton(main,text="استخدم مكتبتي المحلية SUSU666",variable=self.include_knowledge,bg=BG,fg=MUTED,selectcolor=PANEL,activebackground=BG).pack(anchor="e",padx=30,pady=2)
        self.remote_knowledge_consent=tk.BooleanVar(value=False)
        tk.Checkbutton(main,text="أوافق بشكل منفصل على إرسال مقتطفات المكتبة للمزود الخارجي",variable=self.remote_knowledge_consent,bg=BG,fg=MUTED,selectcolor=PANEL,activebackground=BG).pack(anchor="e",padx=30,pady=2)
        compose=tk.Frame(main,bg=PANEL); compose.pack(fill="x",padx=24,pady=(6,12))
        self.entry=tk.Text(compose,height=3,bg=PANEL,fg=FG,insertbackground=GREEN,wrap="word",relief="flat",font=("Segoe UI",11),padx=12,pady=10)
        self.entry.pack(side="right",fill="both",expand=True); self.entry.bind("<Control-Return>",lambda e:self.send())
        self.btn(compose,"إرسال",self.send,True).pack(side="left",padx=10,pady=10)
        tk.Label(main,text="نسخة سطح مكتب متصلة بـ HighNode Engine • لا يوجد تحويل إلى مزود نماذج خارجي",bg=BG,fg="#687384",font=("Segoe UI",8)).pack(pady=(0,10))

    def add(self,role,text):
        self.chat.configure(state="normal")
        if role=="user": self.chat.insert("end","أنت\n","user")
        elif role=="ai": self.chat.insert("end","HighNode\n","ai")
        else:
            self.chat.insert("end",text+"\n\n","note"); self.chat.see("end"); self.chat.configure(state="disabled"); return
        self.chat.insert("end",text+"\n\n","body"); self.chat.see("end"); self.chat.configure(state="disabled")

    def new_chat(self):
        if self.busy:return
        self.messages=[]; self.chat.configure(state="normal"); self.chat.delete("1.0","end"); self.chat.configure(state="disabled")
        self.add("note","ابدأ محادثة جديدة مع محرك HighNode.")

    def health(self):
        base,token=self.base,self.token
        def run():
            try:self.events.put(("health",request(base,token,"/health",timeout=10)))
            except Exception as e:self.events.put(("health_error",str(e)))
        threading.Thread(target=run,daemon=True).start()

    def settings(self):
        w=tk.Toplevel(self); w.title("إعداد محرك HighNode"); w.configure(bg=BG); w.transient(self); w.grab_set()
        f=tk.Frame(w,bg=BG,padx=22,pady=18); f.pack(fill="both",expand=True)
        tk.Label(f,text="عنوان API",bg=BG,fg=MUTED).pack(anchor="e")
        url=tk.Entry(f,width=52,bg=PANEL,fg=FG,insertbackground=GREEN,relief="flat"); url.insert(0,self.base); url.pack(fill="x",pady=(4,14),ipady=8)
        tk.Label(f,text="مفتاح API الشخصي",bg=BG,fg=MUTED).pack(anchor="e")
        key=tk.Entry(f,width=52,show="•",bg=PANEL,fg=FG,insertbackground=GREEN,relief="flat"); key.insert(0,self.token); key.pack(fill="x",pady=(4,14),ipady=8)
        tk.Label(f,text="محلي: http://127.0.0.1:8000  |  عن بُعد: HTTPS فقط\nيُحفظ المفتاح في Windows Credential Manager.",bg=BG,fg=MUTED,justify="right").pack(anchor="e",pady=8)
        def save():
            try:
                base=api_url(url.get()); token=key.get().strip()
                import keyring
                if token:keyring.set_password("HighNode Desktop","api-token",token)
                else:
                    try:keyring.delete_password("HighNode Desktop","api-token")
                    except keyring.errors.PasswordDeleteError:pass
                self.base,self.token=base,token
                config_path().write_text(json.dumps({"api_base":base},ensure_ascii=False),encoding="utf-8")
                w.destroy(); self.health()
            except Exception as e:messagebox.showerror("HighNode",str(e),parent=w)
        self.btn(f,"حفظ واختبار الاتصال",save,True).pack(fill="x",pady=8)

    def send(self):
        if self.busy:return
        text=self.entry.get("1.0","end").strip()
        if not text:return
        if len(text)>20000:messagebox.showwarning("HighNode","الرسالة طويلة جداً.");return
        self.entry.delete("1.0","end")
        self.messages.append({"role":"user","content":text}); self.add("user",text); self.add("note","محرك HighNode يعالج رسالتك…")
        self.busy=True; payload={"messages":self.messages[-64:],"mode":self.mode.get(),"allow_remote_data":self.remote_consent.get(),"include_knowledge":self.include_knowledge.get(),"allow_remote_knowledge":self.remote_knowledge_consent.get(),"max_tokens":512,"temperature":0.7,"top_p":0.9,"web_search":self.web.get()}
        base,token=self.base,self.token
        def run():
            try:
                result=request(base,token,"/v1/chat/completions",payload)
                self.events.put(("answer",result["choices"][0]["message"]["content"],result.get("sources",[])))
            except Exception as e:self.events.put(("error",str(e)))
        threading.Thread(target=run,daemon=True).start()

    def drain(self):
        try:
            while True:
                event=self.events.get_nowait()
                if event[0]=="health":
                    ready=event[1].get("status")=="ready" or bool(event[1].get("model_loaded")); label="MODEL READY" if ready else "API ONLINE • PROVIDER NOT READY"; color=GREEN if ready else "#FFCA70"
                    self.badge.configure(text=label,fg=color); self.status.configure(text="● "+label,fg=color)
                elif event[0]=="health_error":
                    self.badge.configure(text="ENGINE OFFLINE",fg="#FF5577"); self.status.configure(text="● المحرك غير متصل",fg="#FF5577")
                elif event[0]=="answer":
                    answer,sources=event[1],event[2]; self.messages.append({"role":"assistant","content":answer}); self.add("ai",answer)
                    if sources:self.add("note","مصادر البحث:\n"+"\n".join(f"{i+1}. {s.get('title','مصدر')} — {s.get('url','')}" for i,s in enumerate(sources[:5])))
                    self.busy=False
                elif event[0]=="error":self.add("note","تعذر إكمال الطلب: "+event[1]); self.busy=False
        except queue.Empty:pass
        self.after(120,self.drain)

if __name__=="__main__": App().mainloop()
