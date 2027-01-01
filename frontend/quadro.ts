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

const edicao = document.querySelector<HTMLDialogElement>(".modal-edicao");
const conteudo = edicao?.querySelector<HTMLElement>(".conteudo-edicao");
const erro = edicao?.querySelector<HTMLElement>(".erro-edicao");

if (edicao && conteudo && erro && typeof edicao.showModal === "function") {
  let carregando = false;
  let salvando = false;

  for (const link of document.querySelectorAll<HTMLAnchorElement>("a[data-edicao]")) {
    link.addEventListener("click", async (evento) => {
      const url = link.dataset.edicao;
      if (!url || evento.ctrlKey || evento.metaKey || evento.shiftKey || evento.altKey) return;

      evento.preventDefault();
      if (carregando || edicao.open) return;

      carregando = true;
      try {
        const resposta = await fetch(url);
        if (!resposta.ok) throw new Error();
        conteudo.innerHTML = await resposta.text();
        erro.hidden = true;
        edicao.showModal();
      } catch {
        window.location.assign(link.href);
      } finally {
        carregando = false;
      }
    });
  }

  edicao.addEventListener("click", (evento) => {
    if (!salvando && evento.target instanceof Element && evento.target.closest("[data-fechar-edicao]")) {
      edicao.close();
    }
  });
  edicao.addEventListener("cancel", (evento) => {
    if (salvando) evento.preventDefault();
  });

  edicao.addEventListener("submit", async (evento) => {
    const formulario = evento.target;
    if (!(formulario instanceof HTMLFormElement)) return;

    evento.preventDefault();
    if (salvando) return;

    salvando = true;
    erro.hidden = true;
    const botao = formulario.querySelector<HTMLButtonElement>('button[type="submit"]')!;
    botao.disabled = true;
    try {
      const resposta = await fetch(formulario.action, {
        method: "POST",
        body: new FormData(formulario),
      });
      if (resposta.status === 204) {
        window.location.reload();
      } else if (resposta.status === 400) {
        conteudo.innerHTML = await resposta.text();
        conteudo.querySelector<HTMLInputElement>("#titulo")?.focus();
      } else {
        erro.hidden = false;
      }
    } catch {
      erro.hidden = false;
    } finally {
      salvando = false;
      botao.disabled = false;
    }
  });
}
