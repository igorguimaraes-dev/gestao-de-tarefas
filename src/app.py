import sqlite3
from dataclasses import dataclass
from pathlib import Path

from flask import Flask, abort, g, redirect, render_template, request, url_for

STATUS = ("A Fazer", "Em Progresso", "Concluído")
PRIORIDADES = ("Baixa", "Média", "Alta")


@dataclass
class Tarefa:
    id: int
    titulo: str
    descricao: str
    status: str
    prioridade: str


def banco():
    if "banco" not in g:
        g.banco = sqlite3.connect(g.get("arquivo_banco"))
        g.banco.row_factory = sqlite3.Row
    return g.banco


def criar_app(arquivo_banco=None):
    app = Flask(__name__)
    arquivo = Path(arquivo_banco or Path(app.instance_path) / "tarefas.db")
    arquivo.parent.mkdir(parents=True, exist_ok=True)

    @app.before_request
    def selecionar_banco():
        g.arquivo_banco = arquivo

    @app.teardown_appcontext
    def fechar_banco(erro):
        conexao = g.pop("banco", None)
        if conexao is not None:
            conexao.close()

    with app.app_context():
        selecionar_banco()
        conexao = banco()
        with conexao:
            conexao.execute("BEGIN IMMEDIATE")
            conexao.execute(
                """CREATE TABLE IF NOT EXISTS tarefa (
                    id INTEGER PRIMARY KEY,
                    titulo TEXT NOT NULL,
                    descricao TEXT NOT NULL,
                    status TEXT NOT NULL,
                    prioridade TEXT NOT NULL DEFAULT 'Média'
                )"""
            )
            colunas = conexao.execute("PRAGMA table_info(tarefa)")
            # Preserva as tarefas cadastradas antes da mudança de escopo.
            if not any(coluna["name"] == "prioridade" for coluna in colunas):
                conexao.execute(
                    "ALTER TABLE tarefa ADD COLUMN prioridade TEXT NOT NULL DEFAULT 'Média'"
                )

    @app.context_processor
    def opcoes_formulario():
        return {"opcoes": STATUS, "prioridades": PRIORIDADES}

    def dados_formulario():
        return (
            request.form.get("titulo", "").strip(),
            request.form.get("descricao", "").strip(),
            request.form.get("status", STATUS[0]),
            request.form.get("prioridade", "Média"),
        )

    @app.route("/nova", methods=["GET", "POST"])
    def cadastrar():
        if request.method == "GET":
            status = request.args.get("status")
            return render_template(
                "formulario.html", status_inicial=status if status in STATUS else STATUS[0]
            )

        titulo, descricao, status, prioridade = dados_formulario()
        if not titulo or status not in STATUS or prioridade not in PRIORIDADES:
            return render_template(
                "formulario.html",
                erro="Informe um título e selecione um status e uma prioridade válidos.",
            ), 400

        conexao = banco()
        with conexao:
            conexao.execute(
                "INSERT INTO tarefa (titulo, descricao, status, prioridade) VALUES (?, ?, ?, ?)",
                (titulo, descricao, status, prioridade),
            )
        return redirect(url_for("listar"))

    @app.get("/")
    def listar():
        registros = banco().execute("SELECT * FROM tarefa ORDER BY id DESC")
        colunas = {status: [] for status in STATUS}
        for registro in registros:
            tarefa = Tarefa(**registro)
            colunas[tarefa.status].append(tarefa)
        return render_template("lista.html", colunas=colunas)

    @app.post("/tarefas/<int:id>/status")
    def alterar_status(id):
        status = request.form.get("status")
        if status not in STATUS:
            abort(400, "Selecione um status válido.")

        conexao = banco()
        with conexao:
            resultado = conexao.execute(
                "UPDATE tarefa SET status = ? WHERE id = ?", (status, id)
            )
        if resultado.rowcount == 0:
            abort(404)
        return redirect(url_for("listar"))

    @app.route("/tarefas/<int:id>/editar", methods=["GET", "POST"])
    def editar(id):
        conexao = banco()
        registro = conexao.execute("SELECT * FROM tarefa WHERE id = ?", (id,)).fetchone()
        if registro is None:
            abort(404)

        tarefa = Tarefa(**registro)
        modal = request.args.get("modal") == "1"
        modelo = "_formulario_tarefa.html" if modal else "formulario.html"
        if request.method == "GET":
            return render_template(modelo, tarefa=tarefa, modal=modal)

        titulo, descricao, status, prioridade = dados_formulario()
        if not titulo or status not in STATUS or prioridade not in PRIORIDADES:
            return render_template(
                modelo,
                tarefa=tarefa,
                modal=modal,
                erro="Informe um título e selecione um status e uma prioridade válidos.",
            ), 400

        with conexao:
            conexao.execute(
                "UPDATE tarefa SET titulo = ?, descricao = ?, status = ?, prioridade = ? WHERE id = ?",
                (titulo, descricao, status, prioridade, id),
            )
        if modal:
            return "", 204
        return redirect(url_for("listar"))

    @app.post("/tarefas/<int:id>/excluir")
    def excluir(id):
        conexao = banco()
        with conexao:
            resultado = conexao.execute("DELETE FROM tarefa WHERE id = ?", (id,))
        if resultado.rowcount == 0:
            abort(404)
        return redirect(url_for("listar"))

    return app
