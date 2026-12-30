.PHONY: help install install-dev test lint run ui clean

help:
	@echo "AgroIA Angola — comandos disponíveis:"
	@echo "  make install      instala dependências de runtime"
	@echo "  make install-dev  instala dependências de desenvolvimento"
	@echo "  make test         executa a bateria de testes"
	@echo "  make lint         verifica o código com ruff"
	@echo "  make ui           inicia a interface Gradio"
	@echo "  make clean        remove artefactos de compilação"

install:
	pip install -e .

install-dev:
	pip install -e ".[dev]"

test:
	pytest -q

lint:
	ruff check agroia tests

ui:
	python -m agroia.ui

clean:
	rm -rf build dist *.egg-info .pytest_cache .ruff_cache
	find . -type d -name __pycache__ -exec rm -rf {} + 2>/dev/null || true
