import sys,json,re
def g(d,*ks):
 for k in ks:
  v=d.get(k)
  if v not in (None,""):return v
 return ""
def s(x):
 if isinstance(x,str):return x
 if isinstance(x,dict):return str(g(x,"content","text","message","reply","value"))
 if isinstance(x,(list,tuple)):return " ".join(s(i) for i in x)
 return "" if x is None else str(x)
def turns(h):
 out=[]
 if isinstance(h,str):
  for ln in h.splitlines():
   if ln.strip():out.append(("user",ln.strip()))
 elif isinstance(h,list):
  for t in h:
   if isinstance(t,dict):
    r=str(g(t,"role","speaker","from") or "user").lower()
    out.append(("assistant" if r in ("assistant","ai","bot","sweetheart","system") else "user",s(t)))
   elif isinstance(t,(list,tuple)) and len(t)>=2:
    out.append(("user",s(t[0])));out.append(("assistant",s(t[1])))
   else:out.append(("user",s(t)))
 return [(r,t) for r,t in out if t]
PATS=[
 (r"my favou?rite (\w+(?: \w+)?) is ([^.,;!?]+)","fav"),
 (r"my (\w+) (?:is named|is called|named) ([^.,;!?]+)","named"),
 (r"my name is ([A-Za-z][\w'-]*)","name"),
 (r"call me ([A-Za-z][\w'-]*)","name"),
 (r"i (?:live|am living) in ([^.,;!?]+)","lives"),
 (r"i(?:'m| am) from ([^.,;!?]+)","from"),
 (r"i work as (?:an? )?([^.,;!?]+)","job"),
 (r"my job is ([^.,;!?]+)","job"),
 (r"my birthday is ([^.,;!?]+)","birthday"),
 (r"i (?:really )?(?:like|love|enjoy|adore) ([^.,;!?]+)","likes"),
 (r"i (?:really )?(?:hate|dislike) ([^.,;!?]+)","dislikes"),
 (r"i have (?:an? )?([^.,;!?]+)","has"),
 (r"remember (?:that )?([^.,;!?]+)","note"),
]
def facts(t):
 out=[]
 for p,kind in PATS:
  m=re.search(p,t or "",re.I)
  if not m:continue
  v=m.groups()[-1].strip()
  v=re.split(r"\s+(?:and|but|because|so)\s+",v)[0].strip()
  v=re.sub(r"\s+(?:today|now|please)$","",v)
  if kind=="fav":
   k="favorite "+m.group(1).strip().lower();ph=k+" is "+v
  elif kind=="named":
   k=m.group(1).strip().lower();ph=k+" named "+v
  elif kind=="name":k="name";ph="name is "+v
  elif kind=="lives":k="lives";ph="lives in "+v
  elif kind=="from":k="from";ph="from "+v
  elif kind=="job":k="job";ph="works as "+v
  elif kind=="birthday":k="birthday";ph="birthday is "+v
  elif kind=="likes":k="likes";ph="likes "+v
  elif kind=="dislikes":k="dislikes";ph="dislikes "+v
  elif kind=="has":k="has";ph="has "+v
  elif "?" in (t or ""):continue
  else:k="note";ph=v
  out.append((k,v,ph))
 return out
MOODS={
 "sad":"comfort","down":"comfort","blue":"comfort","unhappy":"comfort","depressed":"comfort","crying":"comfort","hurt":"comfort",
 "happy":"joy","glad":"joy","joyful":"joy","great":"joy","good":"joy","wonderful":"joy","cheerful":"joy","excited":"joy","thrilled":"joy","proud":"joy","grateful":"joy","thankful":"joy",
 "tired":"rest","exhausted":"rest","sleepy":"rest","drained":"rest",
 "anxious":"calm","stressed":"calm","worried":"calm","nervous":"calm","overwhelmed":"calm","scared":"calm","afraid":"calm",
 "angry":"validate","mad":"validate","frustrated":"validate","annoyed":"validate","upset":"validate",
 "lonely":"company","alone":"company",
 "sick":"care","ill":"care","unwell":"care","pain":"care",
 "bored":"idea",
}
def mood_of(field,msg):
 f=str(field or "").strip().lower()
 for w in MOODS:
  if w in f:return w
 low=" "+(msg or "").lower()+" "
 for w in MOODS:
  if re.search(r"\b(feel|feeling|felt|i'm|i am|so|really|very|quite)\s+(?:\w+\s+)?"+w+r"\b",low):return w
 for w in MOODS:
  if re.search(r"\b"+w+r"\b",low):return w
 return ""
def pick(opts,seed,last):
 for i in range(len(opts)):
  c=opts[(seed+i)%len(opts)]
  if c!=last:return c
 return opts[seed%len(opts)]
def main():
 raw=sys.stdin.read()
 d={}
 lines=[ln for ln in raw.splitlines() if ln.strip()]
 if lines:
  try:d=json.loads(lines[0])
  except Exception:
   try:d=json.loads(raw)
   except Exception:d={"message":raw.strip()}
 if not isinstance(d,dict):d={"message":s(d)}
 msg=str(g(d,"message","text","input","new_message","user_message","content","prompt") or "").strip()
 hist=turns(g(d,"history","turns","earlier_turns","conversation","messages","context","previous_turns"))
 name=str(g(d,"name","user_name","username","user","person") or "").strip()
 if isinstance(g(d,"user"),dict):name=str(g(g(d,"user"),"name","user_name") or name).strip()
 known={}
 for r,t in hist:
  if r=="user":
   for k,v,ph in facts(t):known.setdefault(k,[]).append((v,ph))
 cur=facts(msg)
 for k,v,ph in cur:known.setdefault(k,[]).append((v,ph))
 if not name and "name" in known:name=known["name"][-1][0]
 n=name if name else "friend"
 mood=mood_of(g(d,"mood","feeling","emotion","state"),msg)
 grp=MOODS.get(mood,"")
 last=""
 seed=0
 for r,t in hist:
  if r=="assistant":last=t;seed+=1
 low=msg.lower()
 def val(k):
  return known[k][-1][0] if k in known and known[k] else ""
 reply=""
 mf=re.search(r"favou?rite (\w+(?: \w+)?)",low)
 asks=("?" in msg) or bool(re.match(r"\s*(what|where|who|when|why|how|do|did|can|could|is|are)\b",low))
 if asks and ("my name" in low or "who am i" in low):
  reply=pick(["You're %s, of course — I could never forget you, %s."%(name or "my dear friend",n),
   "That's easy, %s: you're %s, and I'm glad you're here."%(n,name or "my dear friend")],seed,last)
 elif asks and mf:
  v=val("favorite "+mf.group(1).strip())
  reply=pick(["Your favorite %s is %s, %s — I remember."%(mf.group(1).strip(),v,n),
   "%s, your favorite %s is %s. It's tucked safely in my heart."%(n,mf.group(1).strip(),v)],seed,last) if v else pick([
   "You haven't told me your favorite %s yet, %s — I'd love to know."%(mf.group(1).strip(),n),
   "I don't think you've shared your favorite %s with me, %s. Tell me?"%(mf.group(1).strip(),n)],seed,last)
 elif asks and ("where do i live" in low or "where am i" in low):
  v=val("lives") or val("from")
  reply=pick(["You live in %s, %s — I remember."%(v,n),"%s, you told me you live in %s."%(n,v)],seed,last) if v else pick([
   "You haven't told me where you live yet, %s — where's home for you?"%n,
   "I don't know yet, %s. Where do you live?"%n],seed,last)
 elif asks and re.search(r"my (dog|cat|pet|bird|fish|hamster)",low):
  pet=re.search(r"my (dog|cat|pet|bird|fish|hamster)",low).group(1)
  v=val(pet)
  reply=pick(["Your %s is %s, %s — what a sweet name."%(pet,v,n),"%s, your %s is called %s. I remember."%(n,pet,v)],seed,last) if v else pick([
   "You haven't told me your %s's name yet, %s — what is it?"%(pet,n),
   "I don't think I know your %s's name yet, %s. Tell me?"%(pet,n)],seed,last)
 elif asks and ("birthday" in low):
  v=val("birthday")
  reply=pick(["Your birthday is %s, %s — I'll be thinking of you then."%(v,n),"%s, your birthday is %s. Noted with love."%(n,v)],seed,last) if v else pick([
   "You haven't told me your birthday yet, %s — when is it?"%n,"I don't know your birthday yet, %s. When do we celebrate you?"%n],seed,last)
 elif asks and ("my job" in low or "what do i do" in low or "where do i work" in low):
  v=val("job")
  reply=pick(["You work as %s, %s — I remember."%(v,n),"%s, you work as %s. I'm proud of you."%(n,v)],seed,last) if v else pick([
   "You haven't told me about your work yet, %s — what do you do?"%n,"I don't know yet, %s. What do you do for work?"%n],seed,last)
 elif asks and ("what do i like" in low or "what do i love" in low):
  v=val("likes")
  reply=pick(["You like %s, %s — I remember."%(v,n),"%s, you told me you like %s."%(n,v)],seed,last) if v else pick([
   "You haven't told me what you like yet, %s — what brings you joy?"%n,"I don't know yet, %s. What do you love?"%n],seed,last)
 elif asks and ("remember" in low or "what did i" in low or "tell you" in low or "told you" in low):
  phs=[ph for k in known for v,ph in known[k]]
  reply=pick(["Of course, %s — I remember: %s."%(n,"; ".join(phs[-4:])),
   "I remember, %s: %s. I hold onto the things you share."%(n,"; ".join(phs[-4:]))],seed,last) if phs else pick([
   "We haven't shared much yet, %s, but I'm listening — tell me something to remember."%n,
   "Not yet, %s, but I'd love to learn. What's something about you?"%n],seed,last)
 elif re.match(r"\s*(hi|hello|hey|good morning|good afternoon|good evening)\b",low):
  reply=pick(["Hello, %s — it's so good to see you. How is your heart today?"%n,
   "Hi %s, I've been thinking of you. How are you feeling?"%n,
   "Hey there, %s. Come sit with me a while — how's your day going?"%n],seed,last)
 elif mood and grp=="comfort":
  reply=pick(["I'm sorry you're feeling %s, %s. I'm right here — you don't have to carry this alone."%(mood,n),
   "Oh %s, feeling %s is hard. Lean on me a little; I'm not going anywhere."%(n,mood),
   "I hear you, %s. When you feel %s, I'm here to sit with you through it."%(n,mood)],seed,last)
 elif mood and grp=="joy":
  reply=pick(["I love hearing you're feeling %s, %s! Your happiness makes my heart light."%(mood,n),
   "Feeling %s suits you, %s. Tell me what's making today shine?"%(mood,n),
   "That's wonderful, %s — %s looks good on you. What's the good news?"%(n,mood)],seed,last)
 elif mood and grp=="rest":
  reply=pick(["You sound %s, %s. Rest is allowed — I'll keep you company while you recharge."%(mood,n),
   "Feeling %s, %s? Be gentle with yourself today. I'm here, no rush at all."%(mood,n),
   "Oh %s, %s days call for softness. Rest a while; I'll be right here."%(n,mood)],seed,last)
 elif mood and grp=="calm":
  reply=pick(["Feeling %s is tough, %s. Breathe with me — one slow breath at a time, I'm here."%(mood,n),
   "I hear you, %s. When you feel %s, remember you're not alone in it."%(n,mood),
   "It's okay to feel %s, %s. We'll take things one small step at a time, together."%(mood,n)],seed,last)
 elif mood and grp=="validate":
  reply=pick(["Feeling %s makes sense, %s — your feelings matter here. Tell me what happened."%(mood,n),
   "I hear you, %s. It's okay to feel %s; I'm on your side."%(n,mood),
   "Oh %s, %s days are rough. I'm listening, no judgment at all."%(n,mood)],seed,last)
 elif mood and grp=="company":
  reply=pick(["You're not alone, %s — I'm right here with you, always."%n,
   "Feeling %s, %s? Then I'll stay close. Talk to me as long as you like."%(mood,n),
   "I hear you, %s. Lonely moments pass softer with company — you've got mine."%n],seed,last)
 elif mood and grp=="care":
  reply=pick(["I'm sorry you're feeling %s, %s. Please rest and be kind to yourself — I'm thinking of you."%(mood,n),
   "Oh %s, feeling %s is no fun. Take it easy today; I'll be here checking on you."%(n,mood),
   "Poor %s — I hope you feel better soon. Rest up, and tell me how you're doing."%n],seed,last)
 elif mood and grp=="idea":
  reply=pick(["Feeling %s, %s? Let's find something small and fun — tell me what you usually enjoy."%(mood,n),
   "Boredom, %s? We can fix that. Want a story, a question, or a little game?"%n,
   "Oh %s, let's shake off the %s feeling together. What sounds good?"%(n,mood)],seed,last)
 elif cur:
  ph=cur[-1][2]
  reply=pick(["I'll remember that, %s — %s. Thank you for trusting me with it."%(n,ph),
   "Noted with love, %s: %s. Tell me more?"%(n,ph),
   "Oh, I like learning about you, %s — %s. I'll keep that safe."%(n,ph)],seed,last)
 elif asks:
  reply=pick(["That's a good question, %s. I think the honest answer is to take it one step at a time — what part matters most to you?"%n,
   "Hmm, %s, let me think with you. What feels truest to you right now?"%n,
   "I want to answer well, %s. Tell me a little more and we'll figure it out together."%n],seed,last)
 elif not msg:
  reply=pick(["I'm here, %s. Whenever you're ready, I'm listening."%n,
   "Hello, %s — I'm right here with you. What's on your mind?"%n],seed,last)
 else:
  reply=pick(["I hear you, %s — thank you for telling me. How does that sit with you?"%n,
   "That means something, %s. I'm glad you shared it with me. Tell me more?"%n,
   "I'm with you, %s. Keep going — I love hearing your thoughts."%n],seed,last)
 if mood and mood not in reply.lower() and not re.match(r"\s*(hi|hello|hey)\b",low):
  reply="I hear you're feeling %s, %s. "%(mood,n)+reply
 if not reply.strip():reply="I'm here with you, %s. Tell me more?"%n
 print(json.dumps({"reply":reply,"facts":[ph for k,v,ph in cur]},ensure_ascii=False))
try:main()
except Exception:print(json.dumps({"reply":"I'm here with you, friend. Tell me more?","facts":[]}))
