from pathlib import Path

import pytest
from fastapi.testclient import TestClient

from perguntorium.web import criar_aplicacao


@pytest.fixture
def cliente():
    app = criar_aplicacao()
    return TestClient(app)


def test_pagina_inicial(cliente):
    resposta = cliente.get("/")

    assert resposta.status_code == 200
    assert "Perguntorium" in resposta.text
    assert "Como funciona o jogo" in resposta.text
    assert "Download PDF" in resposta.text
    assert 'name="arquivos"' in resposta.text


def test_disponibiliza_banco_exemplo(cliente):
    resposta = cliente.get("/banco-exemplo")

    assert resposta.status_code == 200
    assert resposta.headers["content-type"].startswith("application/json")
    assert "cards_quimica_misturas.json" in (
        resposta.headers["content-disposition"]
    )


def test_gera_pdf_com_banco_exemplo(cliente):
    resposta = cliente.post(
        "/gerar",
        data={
            "banco": "exemplo",
            "alunos": "6",
            "cards_por_aluno": "5",
        },
    )

    assert resposta.status_code == 200
    assert resposta.headers["content-type"].startswith("application/pdf")
    assert resposta.content.startswith(b"%PDF")


def test_gera_pdf_pelo_formulario(cliente):
    caminho = Path(__file__).resolve().parents[1] / "cards_quimica_misturas.json"
    conteudo = caminho.read_bytes()

    resposta = cliente.post(
        "/gerar",
        data={
            "banco": "exemplo",
            "alunos": "6",
            "cards_por_aluno": "5",
        },
        files={
            "arquivos": (
                "cards_quimica_misturas.json",
                conteudo,
                "application/json",
            ),
        },
    )

    assert resposta.status_code == 200
    assert resposta.headers["content-type"].startswith("application/pdf")
    assert resposta.content.startswith(b"%PDF")
    assert "atividade.pdf" in resposta.headers["content-disposition"]


def test_rejeita_banco_sem_cobertura(cliente):
    caminho = Path(__file__).resolve().parents[1] / "cards_quimica_misturas.json"
    conteudo = caminho.read_bytes()

    resposta = cliente.post(
        "/gerar",
        data={
            "banco": "proprio",
            "alunos": "1",
            "cards_por_aluno": "5",
        },
        files={
            "arquivos": (
                "cards_quimica_misturas.json",
                conteudo,
                "application/json",
            ),
        },
    )

    assert resposta.status_code == 400
    assert "Aumente" in resposta.text


def test_rejeita_envio_sem_arquivo(cliente):
    resposta = cliente.post(
        "/gerar",
        data={
            "banco": "proprio",
            "alunos": "6",
            "cards_por_aluno": "5",
        },
    )

    assert resposta.status_code == 400
    assert "Selecione pelo menos" in resposta.text


def test_ignora_nome_de_arquivo_fornecido_pelo_cliente(cliente):
    caminho = Path(__file__).resolve().parents[1] / "cards_quimica_misturas.json"
    conteudo = caminho.read_bytes()

    resposta = cliente.post(
        "/gerar",
        data={
            "banco": "proprio",
            "alunos": "6",
            "cards_por_aluno": "5",
        },
        files={
            "arquivos": (
                "../../banco_perigoso.json",
                conteudo,
                "application/json",
            ),
        },
    )

    assert resposta.status_code == 200
    assert resposta.content.startswith(b"%PDF")


def test_rejeita_upload_maior_que_o_limite(cliente):
    resposta = cliente.post(
        "/gerar",
        data={
            "banco": "proprio",
            "alunos": "6",
            "cards_por_aluno": "5",
        },
        files={
            "arquivos": (
                "grande.json",
                b" " * (5 * 1024 * 1024 + 1),
                "application/json",
            ),
        },
    )

    assert resposta.status_code == 413
    assert "até 5 MB" in resposta.text
