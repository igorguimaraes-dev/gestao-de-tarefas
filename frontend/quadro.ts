let cartaoArrastado: HTMLElement | null = null;
let colunaAtiva: HTMLElement | null = null;
const colunas = document.querySelectorAll<HTMLElement>(".coluna");
const busca = document.querySelector<HTMLInputElement>(".busca input");

function textoPesquisavel(texto: string) {
  return texto.toLowerCase().normalize("NFD").replace(/\p{Diacritic}/gu, "");
}

if (busca) {
  busca.closest("label")?.removeAttribute("hidden");
  busca.addEventListener("input", () => {
    const termo = textoPesquisavel(busca.value.trim());
    for (const coluna of colunas) {
      let visiveis = 0;
      for (const cartao of coluna.querySelectorAll<HTMLElement>(".tarefa")) {
        const titulo = cartao.querySelector("h3")?.textContent ?? "";
        const descricao = cartao.querySelector(".descricao")?.textContent ?? "";
        cartao.hidden = !textoPesquisavel(`${titulo} ${descricao}`).includes(termo);
        if (!cartao.hidden) visiveis += 1;
      }
      coluna.querySelector(".contagem")!.textContent = String(visiveis);
      const vazia = coluna.querySelector<HTMLElement>(".coluna-vazia")!;
      vazia.hidden = visiveis > 0;
      vazia.textContent = termo ? "Nenhum resultado nesta coluna." : "Nenhuma tarefa neste status.";
    }
  });
}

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

for (const coluna of colunas) {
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
