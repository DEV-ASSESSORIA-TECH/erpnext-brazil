// Opens a screenshot at full size. Delegated, so it also works after instant navigation.
document.addEventListener("click", (event) => {
  const image = event.target.closest?.("img.br-shot");
  if (!image) return;
  const dialog = document.createElement("dialog");
  dialog.className = "br-zoom";
  const button = document.createElement("button");
  button.type = "button";
  button.setAttribute("aria-label", "Fechar imagem");
  const full = document.createElement("img");
  full.src = image.src;
  full.alt = image.alt;
  button.append(full);
  dialog.append(button);
  dialog.addEventListener("click", () => dialog.close());
  dialog.addEventListener("close", () => dialog.remove());
  document.body.append(dialog);
  dialog.showModal();
});
