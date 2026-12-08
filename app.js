const apiInput=document.getElementById("api-url");
const urlInput=document.getElementById("video-url");
const button=document.getElementById("analyze-button");
const message=document.getElementById("form-message");
const results=document.getElementById("results");
const resultsList=document.getElementById("results-list");
const countLabel=document.getElementById("result-count");
apiInput.value=localStorage.getItem("clips_api_url")||"";
function showMessage(text,type=""){message.textContent=text;message.className="form-message "+type;}
function renderClips(data){
 resultsList.replaceChildren();results.hidden=false;
 countLabel.textContent=(data.clips?.length||0)+" مقطع";
 if(!data.clips||!data.clips.length){resultsList.textContent=data.message||"ما لقيناش لقطات مرشحة فالمعطيات المتاحة.";return;}
 for(const clip of data.clips){
  const card=document.createElement("article");card.className="clip-card";
  const time=document.createElement("div");time.className="clip-time";time.textContent=clip.start+" — "+clip.end;
  const info=document.createElement("div");info.className="clip-info";
  const detail=document.createElement("p");detail.textContent=clip.reason+" · "+(clip.chat_messages??0)+" تعليق";
  const link=document.createElement("a");link.href="https://www.youtube.com/watch?v="+encodeURIComponent(data.video_id)+"&t="+clip.start_seconds+"s";link.target="_blank";link.rel="noopener";link.textContent="فتح اللقطة في YouTube ↗";
  const score=document.createElement("span");score.className="score";score.textContent=(clip.score??0)+"/100";
  info.append(detail,link);card.append(time,info,score);resultsList.append(card);
 }
 if(data.limitations){const note=document.createElement("p");note.className="hint";note.textContent=data.limitations.join(" ");resultsList.append(note);}
}
button.addEventListener("click",async()=>{
 const platform=document.querySelector('input[name="platform"]:checked')?.value;
 if(platform==="kick")return showMessage("ربط Kick مازال ما تبرمجش؛ النسخة الحالية كتدعم YouTube Live فقط.","error");
 const api=apiInput.value.trim().replace(/\/$/,"");const video=urlInput.value.trim();
 if(!api||!video)return showMessage("دخل رابط Backend ورابط بث YouTube.","error");
 try{new URL(api);new URL(video);}catch{return showMessage("تأكد من صحة الروابط.","error");}
 localStorage.setItem("clips_api_url",api);button.disabled=true;button.textContent="كنحللو الشات...";
 results.hidden=true;showMessage("جاري الاتصال بمحرك التحليل وقراءة رسائل الشات...");
 try{
  const response=await fetch(api+"/analyze/youtube-live",{method:"POST",headers:{"Content-Type":"application/json"},body:JSON.stringify({url:video,window_seconds:60,max_results:2000})});
  const data=await response.json();if(!response.ok)throw new Error(data.detail||"Backend request failed");
  renderClips(data);showMessage("سالا التحليل. عدد الرسائل المقروءة: "+data.message_count,"success");
 }catch(error){showMessage("ما قدرناش نكملو التحليل: "+error.message,"error");}
 finally{button.disabled=false;button.innerHTML='اكتشف اللقطات المرشحة <span>↗</span>';}
});
