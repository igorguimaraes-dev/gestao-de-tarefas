# Gestão de Tarefas

Sistema web para uma equipe de logística cadastrar, editar e excluir tarefas e acompanhar o andamento em um quadro Kanban. A interface usa TypeScript e Vite, com Flask e SQLite no servidor.

## Metodologia

O [GitHub Projects](https://github.com/users/igorguimaraes-dev/projects/2) registra as atividades de desenvolvimento nas colunas **To Do**, **In Progress** e **Done**. O quadro dentro do sistema organiza as tarefas da equipe de logística em **A Fazer**, **Em Progresso** e **Concluído**.

O [relatório da parte teórica](docs/Relatorio-Engenharia-de-Software.pdf) reúne os diagramas UML, as evidências do GitHub e as instruções de avaliação. Os diagramas também estão disponíveis como [casos de uso](docs/casos-de-uso.md) e [classes](docs/classes.md).

## Avaliação com Docker Compose

Com Docker e Docker Compose instalados e em execução, abra um terminal na pasta do repositório.

1. Construa a imagem e inicie a aplicação:

   ```sh
   docker compose up --build -d
   ```

2. Abra [http://127.0.0.1:5000](http://127.0.0.1:5000). Use **Nova tarefa** ou o **+** de uma coluna, que já seleciona o status no formulário. Arraste um cartão ou selecione o novo status e clique em **Mover**. Clique em **Editar** para abrir o formulário preenchido sobre o quadro. Ao salvar, o cartão aparece na coluna do status escolhido. **Cancelar** ou **Esc** fecha o formulário. **Excluir** remove a tarefa.

3. Execute os testes e a verificação de qualidade em um contêiner temporário:

   ```sh
   docker compose run --build --rm app sh -c "python -m pytest && python -m ruff check ."
   ```

   O resultado esperado é `13 passed` e `All checks passed!`. Os testes usam um banco temporário. A interface é compilada na construção da imagem. Para conferir a saída do servidor, execute `docker compose logs app`.

4. Ao terminar, pare o ambiente com `docker compose down`. O banco SQLite fica no volume `tarefas` para a próxima execução via Docker.

## Execução local com Make

Com Python 3.12, Node.js 24 e GNU Make instalados, clone o repositório e execute na pasta do projeto:

```sh
make run
```

`make run` prepara o ambiente virtual em `.venv/`, instala as dependências, compila a interface e inicia o Flask. Abra [http://127.0.0.1:5000](http://127.0.0.1:5000). O banco SQLite é criado em `instance/` na primeira execução. Pressione `Ctrl+C` para parar o servidor.

### Testes e qualidade com Make

Execute `make help` para ver o menu. Executar apenas `make` equivale a `make run`.

```sh
make check
```

| Comando | O que faz |
| --- | --- |
| `make help` | Mostra os comandos disponíveis. |
| `make setup` | Prepara o ambiente e instala as dependências. |
| `make run` | Compila a interface e inicia o sistema web. |
| `make test` | Executa os testes automatizados com pytest. |
| `make lint` | Verifica a qualidade do código com Ruff. |
| `make check` | Executa os testes, verifica a qualidade e compila a interface. |

O GitHub Actions compila a interface e executa pytest e Ruff em pushes e pull requests. Os testes cobrem o CRUD, o cadastro por coluna, a movimentação, a edição pelo modal, as validações e a persistência em SQLite.

### Execução sem GNU Make

Crie o ambiente virtual com `python -m venv .venv`. Nos comandos que começam com `python`, use `.\.venv\Scripts\python.exe` no PowerShell ou `.venv/bin/python` no Linux e macOS.

```sh
python -m pip install -r requirements.txt
npm ci
npm run build
python -m flask --app src.app:criar_app run
# Em outro terminal, a partir da mesma pasta:
python -m pytest
python -m ruff check .
```

## Mudança de escopo

O plano inicial incluía título, descrição e status. Depois que o CRUD inicial ficou pronto, foi simulada uma solicitação da equipe de logística para identificar tarefas críticas. O novo card **Adicionar prioridade às tarefas** foi registrado no Kanban. O sistema passou a permitir escolher **Baixa**, **Média** ou **Alta** no cadastro e na edição e a mostrar a prioridade na listagem.

As tarefas que já existiam recebem prioridade Média. Os testes verificam o valor padrão, a edição, a rejeição de valores inválidos e a atualização do banco anterior.
