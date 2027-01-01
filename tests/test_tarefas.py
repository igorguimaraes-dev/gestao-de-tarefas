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
