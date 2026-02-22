async function loadStudents() {
  const res = await fetch(`/dashboard/session/${SESSION_ID}/students`);
  const students = await res.json();

  const table = document.getElementById("studentTable");
  table.innerHTML = "";

  students.forEach(s => {
    const tr = document.createElement("tr");

    const status = s.status === "P" ? "P" : "A";
    const statusClass = status === "P" ? "present" : "absent";

    tr.innerHTML = `
      <td>${s.name}</td>
      <td>
        <button
          class="status-toggle ${statusClass}"
          data-id="${s.student_id}"
          data-status="${status}"
          onclick="toggleStatus(this)"
        >
          ${status}
        </button>
      </td>
      ${MODE === "ai"
        ? `<td>${s.confidence_score ?? "—"}</td>`
        : ""}
    `;

    table.appendChild(tr);
  });
}

function toggleStatus(btn) {
  if (btn.dataset.status === "A") {
    btn.dataset.status = "P";
    btn.textContent = "P";
    btn.classList.remove("absent");
    btn.classList.add("present");
  } else {
    btn.dataset.status = "A";
    btn.textContent = "A";
    btn.classList.remove("present");
    btn.classList.add("absent");
  }
}

async function submitAttendance() {
  const buttons = document.querySelectorAll(".status-toggle");
  const present = [];

  buttons.forEach(btn => {
    if (btn.dataset.status === "P") {
      present.push(parseInt(btn.dataset.id));
    }
  });

  const res = await fetch("/attendance/mark", {
    method: "POST",
    headers: { "Content-Type": "application/json" },
    body: JSON.stringify({
      session_id: SESSION_ID,
      present_student_ids: present
    })
  });

  if (res.ok) {
    window.location.href = `/attendance/explain/${SESSION_ID}/view`;
  } else {
    alert("Failed to submit attendance");
  }
}

loadStudents();
