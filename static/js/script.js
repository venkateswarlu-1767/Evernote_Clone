document.addEventListener("DOMContentLoaded", () => {
  document.querySelectorAll(".flash").forEach(message => {
    setTimeout(() => { message.style.opacity = "0"; setTimeout(() => message.remove(), 450); }, 3200);
  });
});
