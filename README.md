# Perguntorium

Programa em Python para gerar cartas de respostas para sala de aula sem uso de computador ou celular, com material impresso para professores e alunos.

## Objetivo

O software lê um ou mais bancos de questões em JSON, distribui respostas aleatoriamente aos alunos, valida regras do jogo e gera um PDF com:

- cards para os alunos
- gabarito para o professor

## Requisitos

- Python 3.10+
- ReportLab
- pytest

## Instalação

No diretório do projeto, instale as dependências:

```powershell
"C:/Users/Projeto ciências/AppData/Local/Python/pythoncore-3.14-64/python.exe" -m pip install -r requirements.txt
```

## Como usar

### Usar a interface web local

Instale as dependências e execute:

```powershell
.\.venv\Scripts\Activate.ps1
python webapp.py
```

Abra `http://127.0.0.1:5000` no navegador. O endereço atende somente ao computador local.
Também é possível enviar bancos JSON pela página, informar os dados da turma e baixar o PDF.

Para usar o nome local `http://perguntorium.local:5000`, execute o PowerShell como administrador e adicione esta linha ao arquivo de hosts do Windows:

```text
127.0.0.1 perguntorium.local
```

Em seguida, mantenha o servidor iniciado e abra `http://perguntorium.local:5000`.

### Executar a CLI em uma linha

```powershell
"C:/Users/Projeto ciências/AppData/Local/Python/pythoncore-3.14-64/python.exe" main.py --arquivo cards_quimica_misturas.json --alunos 6 --cards-por-aluno 5 --saida exemplo.pdf
```

Também aceita a forma tradicional:

```powershell
"C:/Users/Projeto ciências/AppData/Local/Python/pythoncore-3.14-64/python.exe" main.py cards_quimica_misturas.json --alunos 6 --cards-por-aluno 5 --saida exemplo.pdf
```

### Também pode ser usado interativamente

```powershell
"C:/Users/Projeto ciências/AppData/Local/Python/pythoncore-3.14-64/python.exe" main.py
```

## Regras do MVP

- mínimo de 5 cards por aluno
- cada aluno não recebe a mesma resposta mais de uma vez
- a mesma resposta pode aparecer em alunos diferentes
- se a distribuição não cobrir todas as respostas, o programa pede aumento na quantidade
- o sorteio considera todos os blocos do banco selecionado
- os cards dos alunos ficam em folhas A4 separadas por aluno; o tamanho se ajusta ao conteúdo e à quantidade
- se os cards de um aluno não couberem em uma folha com texto legível, são usadas folhas de continuação exclusivas daquele aluno
- as bordas dos cards servem como linhas de corte; o gabarito permanece separado no mesmo PDF

## Testes

```powershell
"C:/Users/Projeto ciências/AppData/Local/Python/pythoncore-3.14-64/python.exe" -m pytest -q
```

## Estrutura do projeto

- `cards_quimica_misturas.json`: banco exemplo
- `src/perguntorium/loader.py`: leitura e validação do JSON
- `src/perguntorium/distribuicao.py`: regras de distribuição
- `src/perguntorium/pdf.py`: geração do PDF
- `src/perguntorium/cli.py`: interface de linha de comando
- `src/perguntorium/web.py`: interface web local com FastAPI
- `webapp.py`: ponto de entrada da interface web
- `tests/`: testes automatizados
