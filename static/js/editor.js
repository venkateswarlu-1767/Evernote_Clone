document.addEventListener("DOMContentLoaded", () => {
  const editor = document.getElementById("editor");
  if (!editor) return;
  document.querySelectorAll("[data-cmd]").forEach(button => {
    button.addEventListener("click", () => {
      document.execCommand(button.dataset.cmd, false, button.dataset.value || null);
      editor.focus();
    });
  });
  const form = document.getElementById("note-form");
  form.addEventListener("submit", () => {
    document.getElementById("content-hidden").value = editor.innerHTML;
  });
});
