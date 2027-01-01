from dataclasses import dataclass
from pathlib import Path
import sqlite3

from flask import Flask, g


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

    return app
