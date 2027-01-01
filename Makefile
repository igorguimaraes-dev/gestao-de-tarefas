.DEFAULT_GOAL := run

ifeq ($(OS),Windows_NT)
PYTHON ?= python
VENV_PYTHON := .venv/Scripts/python.exe
else
PYTHON ?= python3
VENV_PYTHON := .venv/bin/python
endif

DEPENDENCIAS := .venv/.dependencias

.PHONY: help setup run test lint check

help:
	@echo make help   - Exibe os comandos disponiveis
	@echo make setup  - Prepara o ambiente e instala as dependencias
	@echo make run    - Inicia a aplicacao web
	@echo make test   - Executa os testes com pytest
	@echo make lint   - Verifica o codigo com Ruff
	@echo make check  - Executa os testes e o Ruff

setup: $(DEPENDENCIAS)

run: setup
	"$(VENV_PYTHON)" -m flask --app src.app:criar_app run

test: setup
	"$(VENV_PYTHON)" -m pytest

lint: setup
	"$(VENV_PYTHON)" -m ruff check .

check: test lint

$(VENV_PYTHON):
	$(PYTHON) -m venv .venv

# Atualiza a marca somente depois de instalar as dependências com sucesso.
$(DEPENDENCIAS): requirements.txt $(VENV_PYTHON)
	"$(VENV_PYTHON)" -m pip install -r requirements.txt
	"$(VENV_PYTHON)" -c "from pathlib import Path; Path('$@').touch()"
