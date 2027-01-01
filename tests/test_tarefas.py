import sqlite3

import pytest

from src.app import criar_app


@pytest.fixture
def cliente(tmp_path):
    app = criar_app(tmp_path / "teste.db")
    return app.test_client()


def cadastrar(cliente, **dados):
    return cliente.post("/nova", data={"titulo": "Separar pedidos", **dados})


def test_cadastro_e_listagem(cliente):
    assert "Nenhuma tarefa" in cliente.get("/").text
    resposta = cadastrar(cliente, descricao="Conferir volumes")
    assert resposta.status_code == 302
    lista = cliente.get("/").text
    assert "Separar pedidos" in lista
    assert "Conferir volumes" in lista
    assert "A Fazer" in lista


def test_rejeita_titulo_vazio(cliente):
    resposta = cadastrar(cliente, titulo="   ")
    assert resposta.status_code == 400
    assert "Informe um título" in resposta.text
    assert "Nenhuma tarefa" in cliente.get("/").text


def test_rejeita_status_invalido(cliente):
    assert cadastrar(cliente, status="Outro").status_code == 400


def test_nova_tarefa_abre_com_o_status_da_coluna(cliente):
    formulario = cliente.get("/nova", query_string={"status": "Em Progresso"})
    assert "<option selected>Em Progresso</option>" in formulario.text
    formulario = cliente.get("/nova", query_string={"status": "Outro"})
    assert "<option selected>A Fazer</option>" in formulario.text


def test_move_tarefa_para_outra_coluna_sem_alterar_os_dados(cliente):
    cadastrar(cliente, descricao="Conferir volumes", prioridade="Alta")
    resposta = cliente.post("/tarefas/1/status", data={"status": "Concluído"})
    assert resposta.status_code == 302
    quadro = cliente.get("/").text
    a_fazer = quadro.split('data-status="A Fazer"', 1)[1].split("</section>", 1)[0]
    concluido = quadro.split('data-status="Concluído"', 1)[1].split("</section>", 1)[0]
    assert "Separar pedidos" not in a_fazer
    assert "Separar pedidos" in concluido
    assert "Conferir volumes" in concluido
    assert "Prioridade:</strong> Alta" in concluido


def test_rejeita_coluna_invalida_ou_tarefa_inexistente(cliente):
    cadastrar(cliente)
    assert cliente.post("/tarefas/1/status", data={"status": "Outro"}).status_code == 400
    assert cliente.post("/tarefas/2/status", data={"status": "Concluído"}).status_code == 404


def test_edita_dados_e_status(cliente):
    cadastrar(cliente)
    assert "Separar pedidos" in cliente.get("/tarefas/1/editar").text
    resposta = cliente.post(
        "/tarefas/1/editar",
        data={"titulo": "Conferir pedidos", "status": "Em Progresso"},
    )
    assert resposta.status_code == 302
    lista = cliente.get("/").text
    assert "Conferir pedidos" in lista
    assert "Em Progresso" in lista
    assert "Separar pedidos" not in lista


def test_edita_tarefa_pelo_modal(cliente):
    cadastrar(cliente, descricao="Conferir volumes", prioridade="Alta")
    rota = "/tarefas/1/editar?modal=1"
    resposta = cliente.get(rota)
    assert resposta.status_code == 200
    assert "<main" not in resposta.text
    assert 'value="Separar pedidos"' in resposta.text
    assert "<option selected>Alta</option>" in resposta.text
    invalida = cliente.post(rota, data={"titulo": "   ", "descricao": "Mantida"})
    assert invalida.status_code == 400
    assert 'role="alert"' in invalida.text
    assert "Mantida" in invalida.text
    salva = cliente.post(
        rota, data={"titulo": "Pedidos revisados", "status": "Concluído", "prioridade": "Alta"}
    )
    assert salva.status_code == 204
    assert "Pedidos revisados" in cliente.get("/").text


def test_exclui_apenas_a_tarefa_escolhida(cliente):
    cadastrar(cliente)
    cadastrar(cliente, titulo="Reservar veículo")
    assert cliente.post("/tarefas/1/excluir").status_code == 302
    lista = cliente.get("/").text
    assert "Separar pedidos" not in lista
    assert "Reservar veículo" in lista
    assert cliente.post("/tarefas/1/excluir").status_code == 404


def test_mantem_dados_ao_reiniciar(tmp_path):
    arquivo = tmp_path / "tarefas.db"
    cadastrar(criar_app(arquivo).test_client())
    assert "Separar pedidos" in criar_app(arquivo).test_client().get("/").text


def test_prioridade_padrao_e_edicao(cliente):
    cadastrar(cliente)
    assert "Prioridade:</strong> Média" in cliente.get("/").text
    edicao = cliente.post(
        "/tarefas/1/editar",
        data={"titulo": "Separar pedidos", "prioridade": "Alta"},
    )
    assert edicao.status_code == 302
    assert "Prioridade:</strong> Alta" in cliente.get("/").text


def test_rejeita_prioridade_invalida(cliente):
    assert cadastrar(cliente, prioridade="Urgente").status_code == 400


def test_tarefa_anterior_recebe_prioridade_media(tmp_path):
    arquivo = tmp_path / "tarefas.db"
    with sqlite3.connect(arquivo) as conexao:
        conexao.executescript(
            """CREATE TABLE tarefa (
                id INTEGER PRIMARY KEY, titulo TEXT NOT NULL,
                descricao TEXT NOT NULL, status TEXT NOT NULL
            );
            INSERT INTO tarefa VALUES (1, 'Conferir estoque', '', 'A Fazer');"""
        )
    conexao.close()
    lista = criar_app(arquivo).test_client().get("/").text
    assert "Conferir estoque" in lista
    assert "Prioridade:</strong> Média" in lista
