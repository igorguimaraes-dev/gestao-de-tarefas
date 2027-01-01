.DEFAULT_GOAL := run

ifeq ($(OS),Windows_NT)
PYTHON ?= python
VENV_PYTHON := .venv/Scripts/python.exe
else
PYTHON ?= python3
VENV_PYTHON := .venv/bin/python
endif

DEPENDENCIAS := .venv/.dependencias
NODE_DEPS := node_modules/.package-lock.json
QUADRO := src/static/dist/quadro.js

.PHONY: help setup run test lint check

help:
	@echo make help   - Exibe os comandos disponiveis
	@echo make setup  - Prepara o ambiente e instala as dependencias
	@echo make run    - Compila o quadro e inicia a aplicacao web
	@echo make test   - Executa os testes com pytest
	@echo make lint   - Verifica o codigo com Ruff
	@echo make check  - Executa os testes, o Ruff e a compilacao do quadro

setup: $(DEPENDENCIAS) $(NODE_DEPS)

run: setup $(QUADRO)
	"$(VENV_PYTHON)" -m flask --app src.app:criar_app run

test: $(DEPENDENCIAS)
	"$(VENV_PYTHON)" -m pytest

lint: $(DEPENDENCIAS)
	"$(VENV_PYTHON)" -m ruff check .

check: test lint $(QUADRO)

$(QUADRO): $(NODE_DEPS) frontend/quadro.ts tsconfig.json vite.config.ts
	npm run build

$(NODE_DEPS): package.json package-lock.json
	npm ci

$(VENV_PYTHON):
	$(PYTHON) -m venv .venv

# Atualiza a marca somente depois de instalar as dependências com sucesso.
$(DEPENDENCIAS): requirements.txt $(VENV_PYTHON)
	"$(VENV_PYTHON)" -m pip install -r requirements.txt
	"$(VENV_PYTHON)" -c "from pathlib import Path; Path('$@').touch()"
