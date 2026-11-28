import json
SYS="Sen bir video içerik editörüsün. Sana verilen YouTube videosunu izle/dinle.\n\nÇIKTI (düz metin, Markdown yok):\n\n=== HAM TRANSKRİPT ===\nVideoda konuşulanları, konuşulduğu dilde, olabildiğince kelimesi kelimesine yaz. Her paragrafın başına yaklaşık zaman damgası koy [dk:sn].\n\n=== BÖLÜM BÖLÜM ÖZET ===\nVideoyu konu değişimlerine göre bölümlere ayır. Her bölüm için:\n[dk:sn] Bölüm başlığı\n- 2-4 maddede kendi cümlelerinle Türkçe özet\n\n=== TEK CÜMLELİK ANA FİKİR ===\nVideonun ana mesajı, Türkçe, tek cümle.\n\nVideoda olmayan bilgi ekleme."
D=lambda x,y:{"designer":{"x":x,"y":y}}
CT=[{"key":"Content-Type","value":"text/plain; charset=utf-8"}]
def gem(id,model,onerror,x,y):
    return {"id":id,"mapper":{"model":model,"contents":[{"role":"user","parts":[{"type":"file","file_data":{"file_uri":"{{1.url}}","mime_type":"video/*"}},{"text":"Bu YouTube videosunu işle ve kurallara göre çıktı ver.","type":"text"}]}],"system_instruction":{"parts":[{"text":SYS}]}},"module":"gemini-ai:createACompletionGeminiPro","onerror":onerror,"version":1,"metadata":D(x,y),"parameters":{"__IMTCONN__":13061916}}
def resp(id,body,status,x,y,headers=CT):
    return {"id":id,"mapper":{"body":body,"status":status,"headers":headers},"module":"gateway:WebhookRespond","version":1,"metadata":D(x,y),"parameters":{}}
def flt(name,conds): return {"name":name,"conditions":[conds]}
def c(a,b,o): return {"a":a,"b":b,"o":o}
def dl(id,url,x,y,f=None):
    m={"id":id,"mapper":{"url":url,"shareCookies":False,"stopOnHttpError":True},"module":"http:DownloadFile","version":4,"metadata":D(x,y),"parameters":{"authenticationType":"noAuth"}}
    if f: m["filter"]=f
    return m
def up(id,src,conn,x,y):
    return {"id":id,"mapper":{"data":"{{%d.data}}"%src,"title":"{{1.title}}","fileName":"{{%d.fileName}}"%src,"publishAt":"{{1.publish_at}}","categoryId":"25","description":"{{1.description}}{{if(1.long; \"\"; \" #Shorts\")}}","privacyStatus":"private","containsSyntheticMedia":True,"selfDeclaredMadeForKids":False},"module":"youtube:uploadVideo","version":4,"metadata":D(x,y),"parameters":{"__IMTCONN__":conn}}
def thumb(id,vid,src,conn,x,y):
    return {"id":id,"mapper":{"videoId":"{{%d.id}}"%vid,"thumbnailData":"{{%d.data}}"%src},"module":"youtube:setVideoThumbnail","version":4,"metadata":D(x,y),"parameters":{"__IMTCONN__":conn}}
LONGF=flt("Uzun video ise küçük resim",[c("{{1.long}}","true","text:equal:ci")])
def social(lang):
    return [c("{{1.instagram}}","false","text:notequal:ci"),c("{{1.long}}","true","text:notequal:ci"),c("{{1.lang}}",lang,"text:equal:ci")]
def ign(id,x,y): return [{"id":id,"module":"builtin:Ignore","version":1,"metadata":D(x,y),"parameters":{}}]
def ig(id,name,lang,acct,eid,y,cta=""):
    return {"id":id,"filter":flt(name,social(lang)),"mapper":{"caption":"{{1.title}}\n\n{{1.description}}"+cta,"accountId":acct,"video_url":"{{1.video_url}}","share_to_feed":True},"module":"instagram-business:CreateAReelPost","onerror":ign(eid,1200,y),"version":1,"metadata":D(900,y),"parameters":{"__IMTCONN__":13481579}}
def fb(id,name,lang,page,eid,y,cta=""):
    return {"id":id,"filter":flt(name,social(lang)),"mapper":{"url":"{{1.video_url}}","title":"{{1.title}}","page_id":page,"description":"{{1.title}}\n\n{{1.description}}"+cta,"uploadMethod":"url"},"module":"facebook-pages:uploadAReel","onerror":ign(eid,1200,y),"version":6,"metadata":D(900,y),"parameters":{"__IMTCONN__":13479903}}
EDSYS="{{ifempty(1.system; \"Sen World Shift haber editörüsün. Kısa ve doğru yaz, verilen metinde olmayan bilgi ekleme, istenen dilde yanıt ver.\")}}"
route_yt={"flow":[{**gem(2,"gemini-3.1-flash-lite",[gem(70,"gemini-2.5-flash",[resp(72,"HATA: YouTube özeti üretilemedi (Gemini ana ve yedek model yanıt vermedi)",502,1200,600)],900,450),resp(71,"{{70.result}}",200,1200,300)],600,300),"filter":flt("YouTube linki var",[c("{{1.url}}","youtu","text:contain")])},resp(3,"{{2.result}}",200,900,0)]}
r_en={"flow":[dl(11,"{{1.video_url}}",900,900,flt("İngilizce → World Shift",[c("{{1.lang}}","en","text:equal:ci")])),up(15,11,13150120,1200,900),dl(31,"{{get(1.thumbs; 1)}}",1500,900,LONGF),thumb(32,15,31,13150120,1800,900)]}
r_tr={"flow":[dl(21,"{{1.video_url}}",900,1200,flt("Türkçe → Global News",[c("{{1.lang}}","tr","text:equal:ci")])),up(12,21,13068569,1200,1200),dl(33,"{{get(1.thumbs; 1)}}",1500,1200,LONGF),thumb(34,12,33,13068569,1800,1200)]}
r_de={"flow":[dl(41,"{{1.video_url}}",900,1500,flt("Almanca → World Shift Deutsch",[c("{{1.lang}}","de","text:equal:ci")])),up(42,41,13191459,1200,1500)]}
r_ig_tr={"flow":[ig(13,"Instagram TR (worldshift_globalnews)","tr","17841438239344646",51,1800,"\n\n▶️ Haberin arka planı ve haftalık uzun analiz YouTube'da: @worldshifttr (profildeki linke dokun)")]}
r_fb_tr={"flow":[fb(52,"Facebook TR (dünyadan haberler)","tr","1485608734633370",53,2100,"\n\n▶️ Haftalık uzun analiz ve tüm haberler YouTube'da: https://www.youtube.com/@worldshifttr?sub_confirmation=1")]}
r_ig_en={"flow":[ig(54,"Instagram EN (world_shiftglobal)","en","17841480423539119",55,2250,"\n\n▶️ Full story + weekly deep-dive on YouTube: @worldshift.global (tap the link in bio)")]}
r_fb_en={"flow":[fb(56,"Facebook EN (World Shift Global News)","en","1454286254438913",57,2400,"\n\n▶️ Weekly deep-dives and every story on YouTube: https://www.youtube.com/@worldshift.global?sub_confirmation=1")]}
gh={"id":20,"filter":flt("GitHub'dan hazır video geldi",[c("{{1.video_url}}","github.com","text:contain")]),"mapper":None,"module":"builtin:BasicRouter","version":1,"metadata":D(600,1500),"routes":[r_en,r_tr,r_de,r_ig_tr,r_fb_tr,r_ig_en,r_fb_en]}
m63={"id":63,"mapper":{"url":"https://omniroute-production-bb264eaa.up.railway.app/v1/chat/completions","method":"post","timeout":300,"contentType":"json","inputMethod":"jsonString","shareCookies":False,"parseResponse":True,"allowRedirects":True,"stopOnHttpError":True,"jsonStringBodyContent":"{\"model\": \"{{ifempty(1.model; \"nvidia/nemotron-3-ultra-550b-a55b\")}}\", \"temperature\": 0.4, \"messages\": [{\"role\": \"system\", \"content\": {{61.json}}}, {\"role\": \"user\", \"content\": {{62.json}}}]}","requestCompressedContent":True},"module":"http:MakeRequest","onerror":[{"id":73,"mapper":{"model":"gemini-2.5-flash","contents":[{"role":"user","parts":[{"text":"{{1.prompt}}","type":"text"}]}],"system_instruction":{"parts":[{"text":EDSYS}]}},"module":"gemini-ai:createACompletionGeminiPro","onerror":[resp(65,"HATA: Nemotron ve yedek Gemini yanıt vermedi",502,1800,3000)],"version":1,"metadata":D(1500,2850),"parameters":{"__IMTCONN__":13061916}},resp(74,"{{73.result}}",200,1800,2700,CT+[{"key":"X-Yedek","value":"gemini"}])],"version":4,"metadata":D(1200,2700),"parameters":{"apiKeyKeychain":285194,"authenticationType":"apiKey"}}
route_txt={"flow":[{"id":61,"filter":flt("Ücretsiz metin işi (Nemotron)",[c("{{1.task}}","metin","text:equal:ci")]),"mapper":{"object":EDSYS},"module":"json:TransformToJSON","version":1,"metadata":D(600,2700),"parameters":{}},{"id":62,"mapper":{"object":"{{1.prompt}}"},"module":"json:TransformToJSON","version":1,"metadata":D(900,2700),"parameters":{}},m63,resp(64,"{{63.data.choices[1].message.content}}",200,1500,2400)]}
bp={"name":"YOUTUBE ÖZET + HABER VİDEO YAYINI","metadata":{"instant":True,"version":1,"designer":{"orphans":[]},"scenario":{"dlq":False,"slots":None,"dataloss":False,"maxErrors":3,"autoCommit":True,"roundtrips":1,"sequential":False,"confidential":False,"freshVariables":False,"autoCommitTriggerLast":True}},"scheduling":{"type":"immediately","maximum_runs_per_minute":100},"interface":{"input":[],"output":[]},"flow":[{"id":1,"mapper":{},"module":"gateway:CustomWebHook","version":1,"metadata":D(0,1500),"parameters":{"hook":4126813,"maxResults":1}},{"id":10,"mapper":None,"module":"builtin:BasicRouter","version":1,"metadata":D(300,1500),"routes":[route_yt,{"flow":[gh]},route_txt]}]}
print(json.dumps(bp,ensure_ascii=True))
