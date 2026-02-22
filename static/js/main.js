async function loadDashboard() {
  const res = await fetch("/dashboard/summary");
  const data = await res.json();

  document.getElementById("totalSessions").innerText = data.total_sessions;
  document.getElementById("flaggedSessions").innerText = data.flagged_sessions;
  document.getElementById("overrides").innerText = data.overrides_last_7_days;

  document.getElementById("integrityHealth").innerText =
    data.flagged_sessions > 0 ? "Attention ⚠️" : "Stable ✓";

  const table = document.getElementById("recentSessions");
  table.innerHTML = "";

  data.recent_sessions.forEach(s => {
    const tr = document.createElement("tr");

    tr.innerHTML = `
      <td>${s.class_name}</td>
      <td>${s.date}</td>
      <td>${s.source}</td>
      <td>${s.integrity_flags > 0 ? "⚠️" : "✓"}</td>
      <td>
        <a href="/attendance/explain/${s.session_id}/view">
          View Explainability
        </a>
      </td>
    `;

    table.appendChild(tr);
  });
}

loadDashboard();

document.addEventListener("DOMContentLoaded", () => {
  document.querySelectorAll(".attendance-toggle").forEach(toggle => {
    toggle.addEventListener("click", () => {
      const input = toggle.querySelector("input");
      const track = toggle.querySelector(".toggle-track");
      const knob = toggle.querySelector(".toggle-knob");
      const text = toggle.querySelector(".toggle-text");

      if (input.value === "A") {
        // switch to PRESENT
        input.value = "P";
        track.classList.remove("bg-red-500");
        track.classList.add("bg-green-500");
        knob.style.transform = "translateX(120px)";
        text.textContent = "PRESENT";
      } else {
        // switch to ABSENT
        input.value = "A";
        track.classList.remove("bg-green-500");
        track.classList.add("bg-red-500");
        knob.style.transform = "translateX(0)";
        text.textContent = "ABSENT";
      }
    });
  });
});
