document.addEventListener("DOMContentLoaded", () => {
  const calendar = document.getElementById("calendar-app");
  if (!calendar) return;
  const events = JSON.parse(calendar.dataset.events || "[]").filter(Boolean);
  const counts = {};
  events.forEach(value => {
    const day = value.slice(0,10);
    counts[day] = (counts[day] || 0) + 1;
  });
  const days = Object.entries(counts).sort((a,b) => a[0].localeCompare(b[0]));
  calendar.innerHTML = days.length
    ? `<h3>Upcoming reminder dates</h3><div class="tag-list">${days.map(([day,count]) => `<span class="tag">${day} · ${count} reminder(s)</span>`).join("")}</div>`
    : `<p class="muted">No reminders scheduled yet.</p>`;
});
