from pathlib import Path
from tempfile import TemporaryDirectory

from fastapi import FastAPI, File, Form, Request, UploadFile
from fastapi.responses import HTMLResponse, Response
from fastapi.templating import Jinja2Templates

from .cli import executar_atividade
from .distribuicao import CoberturaInsuficienteError


TAMANHO_MAXIMO_UPLOAD_BYTES = 5 * 1024 * 1024


def criar_aplicacao():
    app = FastAPI(title="Perguntorium")
    banco_exemplo = Path(__file__).parent / "data" / "cards_quimica_misturas.json"
    templates = Jinja2Templates(directory=str(Path(__file__).parent / "templates"))

    @app.get("/", response_class=HTMLResponse)
    def index(request: Request):
        return templates.TemplateResponse(
            request=request,
            name="index.html",
        )

    @app.get("/banco-exemplo")
    def baixar_banco_exemplo():
        return Response(
            content=banco_exemplo.read_bytes(),
            media_type="application/json",
            headers={
                "Content-Disposition":
                    'attachment; filename="cards_quimica_misturas.json"',
            },
        )

    @app.post("/gerar")
    async def gerar(
        request: Request,
        banco: str = Form(default=""),
        alunos: str = Form(default=""),
        cards_por_aluno: str = Form(default=""),
        arquivos: list[UploadFile] = File(default=[]),
    ):
        arquivos_validos = [
            arquivo for arquivo in arquivos
            if arquivo.filename
        ]

        if banco == "proprio" and not arquivos_validos:
            return templates.TemplateResponse(
                request=request,
                name="index.html",
                context={
                    "erro": "Selecione pelo menos um arquivo JSON.",
                },
                status_code=400,
            )
        if banco not in {"exemplo", "proprio"} and not arquivos_validos:
            return templates.TemplateResponse(
                request=request,
                name="index.html",
                context={
                    "erro": "Selecione pelo menos um arquivo JSON.",
                },
                status_code=400,
            )

        try:
            numero_alunos = int(alunos)
            quantidade_cards = int(cards_por_aluno)
        except ValueError:
            return templates.TemplateResponse(
                request=request,
                name="index.html",
                context={
                    "erro":
                        "Informe números inteiros para alunos e cards por aluno.",
                },
                status_code=400,
            )

        if numero_alunos < 1:
            return templates.TemplateResponse(
                request=request,
                name="index.html",
                context={
                    "erro": "O número de alunos deve ser maior que zero.",
                },
                status_code=400,
            )

        if quantidade_cards < 5:
            return templates.TemplateResponse(
                request=request,
                name="index.html",
                context={
                    "erro": "A quantidade mínima é de 5 cards por aluno.",
                },
                status_code=400,
            )

        try:
            with TemporaryDirectory() as diretorio_temporario:
                diretorio = Path(diretorio_temporario)
                caminhos = []

                if banco == "exemplo":
                    caminhos.append(banco_exemplo)
                else:
                    for indice, arquivo_envio in enumerate(arquivos_validos, start=1):
                        conteudo = await arquivo_envio.read()
                        if len(conteudo) > TAMANHO_MAXIMO_UPLOAD_BYTES:
                            return templates.TemplateResponse(
                                request=request,
                                name="index.html",
                                context={
                                    "erro":
                                        "Cada banco JSON deve ter até 5 MB.",
                                },
                                status_code=413,
                            )

                        nome = f"banco_{indice}.json"
                        caminho = diretorio / nome
                        caminho.write_bytes(conteudo)
                        caminhos.append(caminho)

                pdf_temporario = diretorio / "atividade.pdf"
                executar_atividade(
                    caminhos,
                    numero_alunos,
                    quantidade_cards,
                    pdf_temporario,
                )
                conteudo_pdf = pdf_temporario.read_bytes()

            return Response(
                content=conteudo_pdf,
                media_type="application/pdf",
                headers={
                    "Content-Disposition":
                        'attachment; filename="atividade.pdf"',
                },
            )
        except CoberturaInsuficienteError as erro:
            return templates.TemplateResponse(
                request=request,
                name="index.html",
                context={"erro": str(erro)},
                status_code=400,
            )
        except (FileNotFoundError, ValueError) as erro:
            return templates.TemplateResponse(
                request=request,
                name="index.html",
                context={
                    "erro": f"Não foi possível gerar o PDF: {erro}",
                },
                status_code=400,
            )

    return app


def iniciar():
    import os

    import uvicorn

    porta = int(os.environ.get("PORT", "5000"))
    uvicorn.run(app, host="0.0.0.0", port=porta)


app = criar_aplicacao()
