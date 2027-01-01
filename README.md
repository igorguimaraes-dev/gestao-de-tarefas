# Gestão de Tarefas

Sistema web para uma equipe de logística cadastrar e acompanhar suas tarefas. O escopo inicial é cadastrar, listar, editar e excluir tarefas. Cada tarefa tem título, descrição opcional e um status de andamento.

## Metodologia

O projeto usa Kanban para acompanhar as atividades de desenvolvimento. Cada tarefa é registrada no [GitHub Projects](https://github.com/users/igorguimaraes-dev/projects/2) e passa pelas colunas **To Do**, **In Progress** e **Done**.

O [relatório da parte teórica](docs/Relatorio-Engenharia-de-Software.pdf) reúne os diagramas UML, as evidências do GitHub e as instruções de avaliação.

## Avaliação com Docker Compose

Com Docker e Docker Compose instalados e em execução, abra um terminal na pasta do repositório.

1. Construa a imagem e inicie a aplicação:

   ```sh
   docker compose up --build -d
   ```

2. Abra [http://127.0.0.1:5000](http://127.0.0.1:5000). Cadastre uma tarefa, confira a prioridade na lista, edite o status e exclua a tarefa para conferir o CRUD.

3. Execute os testes e a verificação de qualidade em um contêiner temporário:

   ```sh
   docker compose run --build --rm app sh -c "python -m pytest && python -m ruff check ."
   ```

   O resultado esperado é `9 passed` e `All checks passed!`. Os testes usam um banco temporário. Se precisar conferir a saída do servidor, execute `docker compose logs app`.

4. Ao terminar, pare o ambiente com `docker compose down`. O banco SQLite fica no volume `tarefas` para a próxima execução via Docker.

## Execução local com Make

Com Python 3.12 e GNU Make instalados, clone o repositório e execute na pasta do projeto:

```sh
make run
```

`make run` cria o ambiente virtual em `.venv/`, instala as dependências e inicia o Flask. As dependências são reinstaladas quando o arquivo `requirements.txt` muda. Abra [http://127.0.0.1:5000](http://127.0.0.1:5000). O banco SQLite é criado em `instance/` na primeira execução. Pressione `Ctrl+C` para parar o servidor.

### Testes e qualidade com Make

Execute `make help` para ver o menu. Executar apenas `make` equivale a `make run`.

```sh
make check
```

| Comando | O que faz |
| --- | --- |
| `make help` | Mostra os comandos disponíveis. |
| `make setup` | Prepara o ambiente e instala as dependências. |
| `make run` | Inicia o sistema web. |
| `make test` | Executa os testes automatizados com pytest. |
| `make lint` | Verifica a qualidade do código com Ruff. |
| `make check` | Executa os testes e a verificação de qualidade. |

O GitHub Actions executa as mesmas verificações em pushes e pull requests. Os testes usam um banco temporário e cobrem as operações do CRUD, as validações de formulário e a persistência das tarefas.

### Execução sem GNU Make

Crie o ambiente virtual com `python -m venv .venv`. Use o Python do próprio ambiente para executar os comandos abaixo. No PowerShell, substitua `python` por `.\.venv\Scripts\python.exe`; no Linux ou macOS, use `.venv/bin/python`.

```sh
python -m pip install -r requirements.txt
python -m flask --app src.app:criar_app run
# Em outro terminal, a partir da mesma pasta:
python -m pytest
python -m ruff check .
```

## Mudança de escopo

O plano inicial incluía título, descrição e status. Depois que o CRUD inicial ficou pronto, foi simulada uma solicitação da equipe de logística para identificar tarefas críticas. O novo card **Adicionar prioridade às tarefas** foi registrado no Kanban. O sistema passou a permitir escolher **Baixa**, **Média** ou **Alta** no cadastro e na edição e a mostrar a prioridade na listagem.

As tarefas que já existiam recebem prioridade Média. Os testes verificam o valor padrão, a edição, a rejeição de valores inválidos e a atualização do banco anterior.
