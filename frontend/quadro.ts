let cartaoArrastado: HTMLElement | null = null;
let colunaAtiva: HTMLElement | null = null;

function limparDestino() {
  colunaAtiva?.classList.remove("destino");
  colunaAtiva = null;
}

for (const cartao of document.querySelectorAll<HTMLElement>(".tarefa")) {
  cartao.draggable = true;
  cartao.addEventListener("dragstart", (evento) => {
    if (!evento.dataTransfer) return;

    cartaoArrastado = cartao;
    evento.dataTransfer.effectAllowed = "move";
    evento.dataTransfer.setData("text/plain", "tarefa");
    cartao.classList.add("arrastando");
  });

  cartao.addEventListener("dragend", () => {
    cartao.classList.remove("arrastando");
    cartaoArrastado = null;
    limparDestino();
  });
}

for (const coluna of document.querySelectorAll<HTMLElement>(".coluna")) {
  coluna.addEventListener("dragover", (evento) => {
    if (!cartaoArrastado || coluna.contains(cartaoArrastado)) return;

    evento.preventDefault();
    if (evento.dataTransfer) evento.dataTransfer.dropEffect = "move";
    if (colunaAtiva !== coluna) {
      limparDestino();
      colunaAtiva = coluna;
      coluna.classList.add("destino");
    }
  });

  coluna.addEventListener("dragleave", (evento) => {
    const proximo = evento.relatedTarget;
    if (colunaAtiva === coluna && !(proximo instanceof Node && coluna.contains(proximo))) {
      limparDestino();
    }
  });

  coluna.addEventListener("drop", (evento) => {
    if (!cartaoArrastado || coluna.contains(cartaoArrastado) || !coluna.dataset.status) return;

    evento.preventDefault();
    limparDestino();
    const formulario = cartaoArrastado.querySelector<HTMLFormElement>(".form-status");
    const seletor = formulario?.querySelector<HTMLSelectElement>('select[name="status"]');
    if (formulario && seletor) {
      seletor.value = coluna.dataset.status;
      formulario.requestSubmit();
    }
  });
}
