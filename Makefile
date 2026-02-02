.PHONY: help install setup run test clean

# Цвета для вывода
GREEN := \033[0;32m
RED := \033[0;31m
NC := \033[0m # No Color

help:
	@echo "Доступные команды:"
	@echo "  $(GREEN)make setup$(NC)     - Настройка проекта (создание директорий)"
	@echo "  $(GREEN)make install$(NC)   - Установка зависимостей"
	@echo "  $(GREEN)make run$(NC)       - Запуск RPA Framework"
	@echo "  $(GREEN)make test$(NC)      - Запуск тестов"
	@echo "  $(GREEN)make lint$(NC)      - Проверка кода линтерами"
	@echo "  $(GREEN)make format$(NC)    - Форматирование кода"
	@echo "  $(GREEN)make clean$(NC)     - Очистка временных файлов"
	@echo "  $(GREEN)make logs$(NC)      - Просмотр последних логов"

setup:
	@echo "$(GREEN)Настройка проекта...$(NC)"
	python scripts/setup.py
	@echo "$(GREEN)Проект настроен!$(NC)"

install:
	@echo "$(GREEN)Установка зависимостей...$(NC)"
	pip install -r requirements.txt
	@echo "$(GREEN)Зависимости установлены!$(NC)"

install-dev:
	@echo "$(GREEN)Установка dev-зависимостей...$(NC)"
	pip install -r requirements-dev.txt
	@echo "$(GREEN)Dev-зависимости установлены!$(NC)"

run:
	@echo "$(GREEN)Запуск RPA Framework...$(NC)"
	python main.py

test:
	@echo "$(GREEN)Запуск тестов...$(NC)"
	python -m pytest tests/ -v --cov=.

lint:
	@echo "$(GREEN)Проверка кода линтерами...$(NC)"
	flake8 .
	mypy .
	@echo "$(GREEN)Проверка завершена!$(NC)"

format:
	@echo "$(GREEN)Форматирование кода...$(NC)"
	black .
	isort .
	@echo "$(GREEN)Код отформатирован!$(NC)"

clean:
	@echo "$(GREEN)Очистка временных файлов...$(NC)"
	find . -type d -name "__pycache__" -exec rm -rf {} + 2>/dev/null || true
	find . -type f -name "*.pyc" -delete
	find . -type f -name "*.log" -delete
	rm -rf var/logs/*.log
	rm -rf var/cache/*
	rm -rf var/temp/*
	rm -rf .coverage
	rm -rf htmlcov
	@echo "$(GREEN)Очистка завершена!$(NC)"

logs:
	@echo "$(GREEN)Последние логи:$(NC)"
	@ls -la var/logs/*.log 2>/dev/null | tail -5 || echo "Логи не найдены"
	@echo ""
	@if ls var/logs/*.log 1>/dev/null 2>&1; then \
		echo "Последний файл лога:"; \
		latest_log=$$(ls -t var/logs/*.log | head -1); \
		echo "$$latest_log"; \
		echo ""; \
		echo "Последние 20 строк:"; \
		tail -20 "$$latest_log"; \
	fi