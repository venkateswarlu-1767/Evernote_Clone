document.addEventListener("DOMContentLoaded", () => {
  const editor = document.getElementById("editor");
  const title = document.getElementById("note-title");
  const status = document.getElementById("save-status");
  if (!editor || !title) return;
  let timer;
  async function saveDraft() {
    status.textContent = "Saving...";
    try {
      const response = await fetch(`/note/${editor.dataset.noteId}/autosave`, {
        method: "POST",
        headers: {"Content-Type":"application/json"},
        body: JSON.stringify({title:title.value, content:editor.innerHTML})
      });
      if (!response.ok) throw new Error("save failed");
      status.textContent = "All changes saved";
    } catch (error) {
      status.textContent = "Autosave failed; click Save note";
    }
  }
  [editor,title].forEach(element => element.addEventListener("input", () => {
    status.textContent = "Unsaved changes";
    clearTimeout(timer);
    timer = setTimeout(saveDraft, 900);
  }));
});
