// Opens a screenshot at full size. Each one goes inside a button, to be reached from the keyboard.
for (const image of document.querySelectorAll("img.br-shot")) {
  const opener = document.createElement("button");
  opener.type = "button";
  opener.className = "br-open";
  opener.setAttribute("aria-label", `Ampliar imagem: ${image.alt}`);
  opener.addEventListener("click", () => zoom(image));
  image.replaceWith(opener);
  opener.append(image);
}

function zoom(image) {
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
  // Closed after the key event: the focus goes back to the opener, which Enter would press again.
  dialog.addEventListener("click", () => setTimeout(() => dialog.close()));
  dialog.addEventListener("close", () => dialog.remove());
  document.body.append(dialog);
  dialog.showModal();
}
