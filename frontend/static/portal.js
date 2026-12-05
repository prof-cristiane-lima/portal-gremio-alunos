const identificar = document.querySelector("#identificar");
const campoNome = document.querySelector("#campo-nome");

if (identificar && campoNome) {
  const nome = campoNome.querySelector("input");

  function mostrarCampoNome() {
    campoNome.hidden = !identificar.checked;
    nome.disabled = !identificar.checked;
    nome.required = identificar.checked;
  }

  identificar.addEventListener("change", mostrarCampoNome);
  mostrarCampoNome();
}
