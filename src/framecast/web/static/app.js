const state = {
  styles: [],
  voices: [],
  refImages: [],
  refVideo: null,
  styleMode: "preset",
  jobId: null,
};

const $ = (id) => document.getElementById(id);

async function loadStyles() {
  const res = await fetch("/api/styles");
  const data = await res.json();
  state.styles = data.styles || [];
  const select = $("styleSelect");
  select.innerHTML = "";
  for (const s of state.styles) {
    const opt = document.createElement("option");
    opt.value = s.slug;
    opt.textContent = `${s.name} (${s.captions.preset} · ${s.pacing.avg_shot_seconds}s cuts)`;
    select.appendChild(opt);
  }
  updateStyleDesc();
}

async function loadVoices() {
  const res = await fetch("/api/voices");
  const data = await res.json();
  state.voices = data.voices || [];
  const select = $("ttsVoice");
  select.innerHTML = "";
  for (const v of state.voices) {
    const opt = document.createElement("option");
    opt.value = v.id;
    opt.textContent = `${v.name} · ${v.tone}`;
    select.appendChild(opt);
  }
}

function updateStyleDesc() {
  const slug = $("styleSelect").value;
  const found = state.styles.find((s) => s.slug === slug);
  $("styleDesc").textContent = found ? found.description : "";
}

$("styleSelect").addEventListener("change", updateStyleDesc);

// Sample idea chips
document.querySelectorAll(".chip").forEach((btn) => {
  btn.addEventListener("click", () => {
    $("idea").value = btn.dataset.idea || "";
  });
});

// Style source tabs
document.querySelectorAll(".tab").forEach((tab) => {
  tab.addEventListener("click", () => {
    document.querySelectorAll(".tab").forEach((t) => t.classList.remove("active"));
    document.querySelectorAll(".tab-panel").forEach((p) => p.classList.remove("active"));
    tab.classList.add("active");
    state.styleMode = tab.dataset.tab;
    $(`tab-${state.styleMode}`).classList.add("active");
  });
});

// Reference images upload & preview
function renderImagePreviews() {
  const list = $("imgPreviewList");
  list.innerHTML = "";
  for (const file of state.refImages) {
    const img = document.createElement("img");
    img.src = URL.createObjectURL(file);
    img.title = file.name;
    list.appendChild(img);
  }
}

$("imgDropzone").addEventListener("click", () => $("refImages").click());
$("refImages").addEventListener("change", (e) => {
  state.refImages = Array.from(e.target.files || []);
  renderImagePreviews();
});

// Reference video upload + live style preview
$("vidDropzone").addEventListener("click", () => $("refVideo").click());
$("refVideo").addEventListener("change", async (e) => {
  const file = e.target.files?.[0];
  if (!file) return;
  state.refVideo = file;
  $("vidLabel").textContent = `Selected: ${file.name} (analyzing cuts & colors...)`;

  const fd = new FormData();
  fd.append("reference_video", file);
  const res = await fetch("/api/extract-style", { method: "POST", body: fd });
  if (res.ok) {
    const data = await res.json();
    const pack = data.style_pack;
    $("vidLabel").textContent = `Cloned: ${file.name}`;
    $("clonedSummary").classList.remove("hidden");
    $("clonedSummary").innerHTML = `
      <strong>${pack.name}</strong><br/>
      Avg cut: ${pack.pacing.avg_shot_seconds}s (${pack.pacing.transition}) ·
      Captions: <code>${pack.captions.preset}</code> ·
      Accent: <span style="color:${pack.color_grade.accent_hex}">${pack.color_grade.accent_hex}</span>
    `;
  }
});

// Safe zone HUD toggle
$("safeZoneToggle").addEventListener("change", (e) => {
  $("reelsHud").classList.toggle("hidden", !e.target.checked);
});

// Render storyboard cards
function renderStoryboard(sb) {
  const container = $("shotsContainer");
  container.innerHTML = "";
  $("sbMeta").textContent = `${sb.shots.length} shots · Style: ${sb.style_slug}`;

  sb.shots.forEach((shot) => {
    const card = document.createElement("div");
    card.className = "shot-card";
    const qaTxt = shot.qa_score != null ? `QA ${(shot.qa_score * 100).toFixed(0)}%` : "No Ref";
    card.innerHTML = `
      <div class="shot-top">
        <div>
          <span class="pill">#${shot.index + 1} ${shot.role}</span>
          <span class="pill pill-zone">Zone: ${shot.caption_zone}</span>
          <span class="pill pill-qa">${qaTxt}</span>
        </div>
        <span class="muted">${shot.duration_seconds}s</span>
      </div>
      <textarea class="shot-narr" rows="2">${shot.narration}</textarea>
      <div class="shot-controls">
        <select class="shot-motion">
          ${["push_in", "pull_out", "pan_left", "pan_right", "ken_burns", "static"]
            .map((m) => `<option value="${m}" ${m === shot.camera_motion ? "selected" : ""}>${m}</option>`)
            .join("")}
        </select>
        <button type="button" class="btn-mini">Update Shot</button>
      </div>
    `;

    card.querySelector(".btn-mini").addEventListener("click", async (ev) => {
      const btn = ev.target;
      btn.disabled = true;
      btn.textContent = "Rendering...";
      const res = await fetch(`/api/jobs/${state.jobId}/shots/${shot.index}`, {
        method: "PATCH",
        headers: { "Content-Type": "application/json" },
        body: JSON.stringify({
          narration: card.querySelector(".shot-narr").value,
          camera_motion: card.querySelector(".shot-motion").value,
          regenerate_clip: true,
        }),
      });
      if (res.ok) {
        const data = await res.json();
        renderStoryboard(data.storyboard);
        const videoEl = $("previewVideo");
        videoEl.src = `/api/jobs/${state.jobId}/video?t=${Date.now()}`;
        videoEl.load();
      }
      btn.disabled = false;
      btn.textContent = "Update Shot";
    });

    container.appendChild(card);
  });
}

// Submit dual-input render job
$("generateBtn").addEventListener("click", async () => {
  const idea = $("idea").value.trim();
  if (!idea) {
    alert("Please enter a video idea first.");
    return;
  }

  $("generateBtn").disabled = true;
  $("progressWrap").classList.remove("hidden");
  $("progressFill").style.width = "5%";
  $("progressText").textContent = "Submitting job...";

  const fd = new FormData();
  fd.append("idea", idea);
  fd.append("style_pack", $("styleSelect").value);
  fd.append("aspect_ratio", $("aspectRatio").value);
  fd.append("visual_backend", $("visualBackend").value);
  fd.append("tts_backend", $("ttsBackend").value);
  fd.append("tts_voice", $("ttsVoice").value);
  fd.append("sfx_backend", $("sfxBackend").value);
  fd.append("auto_bgm", $("autoBgm").checked ? "true" : "false");
  const dur = $("targetDuration").value.trim();
  if (dur) fd.append("target_duration", dur);
  state.refImages.forEach((img) => fd.append("reference_images", img));
  if (state.styleMode === "clone" && state.refVideo) {
    fd.append("reference_video", state.refVideo);
  }

  const res = await fetch("/api/jobs", { method: "POST", body: fd });
  const job = await res.json();
  state.jobId = job.job_id;

  const poll = setInterval(async () => {
    const r = await fetch(`/api/jobs/${state.jobId}`);
    const data = await r.json();
    $("progressFill").style.width = `${data.progress || 0}%`;
    $("progressText").textContent = data.message || data.status;

    if (data.status === "done") {
      clearInterval(poll);
      $("generateBtn").disabled = false;
      if (data.storyboard) renderStoryboard(data.storyboard);

      const vUrl = `/api/jobs/${state.jobId}/video?t=${Date.now()}`;
      $("previewVideo").src = vUrl;
      $("previewVideo").load();

      $("downloadVideoBtn").href = `/api/jobs/${state.jobId}/video`;
      $("downloadVideoBtn").classList.remove("disabled");
      $("downloadStyleBtn").href = `/api/jobs/${state.jobId}/style`;
      $("downloadStyleBtn").classList.remove("disabled");
    } else if (data.status === "failed") {
      clearInterval(poll);
      $("generateBtn").disabled = false;
      alert(`Render failed: ${data.error}`);
    }
  }, 1000);
});

loadStyles();
loadVoices();
