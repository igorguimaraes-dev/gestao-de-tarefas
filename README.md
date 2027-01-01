# Gestão de Tarefas

Sistema web para uma equipe de logística cadastrar e acompanhar suas tarefas. O escopo inicial é cadastrar, listar, editar e excluir tarefas. Cada tarefa tem título, descrição opcional e um status de andamento.

## Metodologia

O projeto usa Kanban para acompanhar as atividades de desenvolvimento. Cada tarefa é registrada no [GitHub Projects](https://github.com/users/igorguimaraes-dev/projects/2) e passa pelas colunas **To Do**, **In Progress** e **Done**.

## Como executar

Com Python 3.12 instalado, clone o repositório e execute os comandos na pasta do projeto:

```sh
python -m venv .venv
```

Ative o ambiente com `.venv\Scripts\Activate.ps1` no PowerShell ou `source .venv/bin/activate` no Linux e macOS. Em seguida:

```sh
python -m pip install -r requirements.txt
python -m flask --app src.app:criar_app run
```

Abra [http://127.0.0.1:5000](http://127.0.0.1:5000). O banco SQLite é criado em `instance/` na primeira execução.

## Testes e qualidade

```sh
python -m pytest
python -m ruff check .
```

O GitHub Actions executa essas verificações em pushes e pull requests. Os testes usam um banco temporário e cobrem as operações do CRUD, as validações de formulário e a persistência das tarefas.

## Mudança de escopo

O plano inicial incluía título, descrição e status. Depois que o CRUD inicial ficou pronto, foi simulada uma solicitação da equipe de logística para identificar tarefas críticas. O novo card **Adicionar prioridade às tarefas** foi registrado no Kanban. O sistema passou a permitir escolher **Baixa**, **Média** ou **Alta** no cadastro e na edição e a mostrar a prioridade na listagem.

As tarefas que já existiam recebem prioridade Média. Os testes verificam o valor padrão, a edição, a rejeição de valores inválidos e a atualização do banco anterior.
