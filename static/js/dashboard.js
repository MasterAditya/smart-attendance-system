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
      <td>
        <span class="${s.integrity_flags > 0 ? 'badge-warning' : 'badge-ok'}">
          ${s.integrity_flags > 0 ? "⚠ Flagged" : "✓ Clean"}
        </span>
      </td>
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
