const urlInput = document.getElementById("video-url");
const analyzeButton = document.getElementById("analyze-button");
const message = document.getElementById("form-message");

function detectPlatform(rawUrl) {
  let parsed;
  try { parsed = new URL(rawUrl.trim()); } catch { return null; }
  const host = parsed.hostname.toLowerCase().replace(/^www\\./, "");
  if (["youtube.com", "m.youtube.com", "youtu.be", "youtube-nocookie.com"].includes(host)) return "YouTube";
  if (host === "kick.com" || host.endsWith(".kick.com")) return "Kick";
  return null;
}

analyzeButton.addEventListener("click", () => {
  const value = urlInput.value.trim();
  if (!value) {
    message.textContent = "دخل الرابط أولاً.";
    message.className = "form-message error";
    return;
  }
  const platform = detectPlatform(value);
  if (!platform) {
    message.textContent = "ما تعرفناش على الرابط. استعمل رابط YouTube أو Kick صحيح.";
    message.className = "form-message error";
    return;
  }
  message.textContent = "الرابط باين أنه من " + platform + " وصيغته مقبولة. تحليل الشات واكتشاف الكليبات غير مفعّل في هاد النسخة بعد.";
  message.className = "form-message success";
});

urlInput.addEventListener("keydown", (event) => {
  if (event.key === "Enter") analyzeButton.click();
});