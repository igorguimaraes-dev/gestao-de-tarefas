from dataclasses import dataclass
from pathlib import Path
import sqlite3

from flask import Flask, abort, g, redirect, render_template, request, url_for


STATUS = ("A Fazer", "Em Progresso", "Concluído")


@dataclass
class Tarefa:
    id: int
    titulo: str
    descricao: str
    status: str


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
        conexao.execute(
            """CREATE TABLE IF NOT EXISTS tarefa (
                id INTEGER PRIMARY KEY,
                titulo TEXT NOT NULL,
                descricao TEXT NOT NULL,
                status TEXT NOT NULL
            )"""
        )
        conexao.commit()

    def dados_formulario():
        return (
            request.form.get("titulo", "").strip(),
            request.form.get("descricao", "").strip(),
            request.form.get("status", STATUS[0]),
        )

    @app.route("/nova", methods=["GET", "POST"])
    def cadastrar():
        if request.method == "GET":
            return render_template("formulario.html", opcoes=STATUS)

        titulo, descricao, status = dados_formulario()
        if not titulo or status not in STATUS:
            return render_template(
                "formulario.html",
                opcoes=STATUS,
                erro="Informe um título e selecione um status válido.",
            ), 400

        conexao = banco()
        with conexao:
            conexao.execute(
                "INSERT INTO tarefa (titulo, descricao, status) VALUES (?, ?, ?)",
                (titulo, descricao, status),
            )
        return redirect(url_for("listar"))

    @app.get("/")
    def listar():
        registros = banco().execute("SELECT * FROM tarefa ORDER BY id DESC")
        tarefas = [Tarefa(**registro) for registro in registros]
        return render_template("lista.html", tarefas=tarefas)

    @app.route("/tarefas/<int:id>/editar", methods=["GET", "POST"])
    def editar(id):
        conexao = banco()
        registro = conexao.execute("SELECT * FROM tarefa WHERE id = ?", (id,)).fetchone()
        if registro is None:
            abort(404)

        tarefa = Tarefa(**registro)
        if request.method == "GET":
            return render_template("formulario.html", opcoes=STATUS, tarefa=tarefa)

        titulo, descricao, status = dados_formulario()
        if not titulo or status not in STATUS:
            return render_template(
                "formulario.html",
                opcoes=STATUS,
                tarefa=tarefa,
                erro="Informe um título e selecione um status válido.",
            ), 400

        with conexao:
            conexao.execute(
                "UPDATE tarefa SET titulo = ?, descricao = ?, status = ? WHERE id = ?",
                (titulo, descricao, status, id),
            )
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
