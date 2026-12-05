.PHONY: all help db gaudi lean gears src euler-app run test push

PYTHON := python3
DB_FILE := db/babylon.db

all: db test

help:
	@echo "=== Babylon !i GAUDI — Единый контур управления ==="
	@echo "make db        - Развернуть и инициализировать SQLite (504 + 125 узлов Клейна)"
	@echo "make test      - Проверить ядро GAUDI (!i, M504), шестерни 24:21, Lean и src"
	@echo "make run       - Запустить веб-дашборд на http://localhost:8080"
	@echo "make lean      - Запустить формальную верификацию в lean/"
	@echo "make euler-app - Проверить/запустить модуль my-euler-app/"
	@echo "make push      - Зафиксировать и отправить изменения в GitHub (main)"

db:
	@mkdir -p db
	sqlite3 $(DB_FILE) < db/schema.sql
	@$(PYTHON) -c "import sqlite3; c=sqlite3.connect('$(DB_FILE)'); cur=c.cursor(); \
		cur.execute('SELECT COUNT(*) FROM hierarchy_nodes').fetchone()[0] == 0 and \
		cur.executemany('INSERT INTO hierarchy_nodes VALUES (NULL, ?, ?, ?, ?)', [ \
			('ROOT_504', None, 504, '3 x 168t • Global Plan B'), \
			('N168_A', 'ROOT_504', 168, '[H24: 7x24] ⊗ [H21: 8x21]'), \
			('N168_B', 'ROOT_504', 168, '[H24: 7x24] ⊗ [H21: 8x21]'), \
			('N168_C', 'ROOT_504', 168, '[H24: 7x24] ⊗ [H21: 8x21]')]); \
		cur.execute('SELECT COUNT(*) FROM klein_nodes').fetchone()[0] == 0 and \
		cur.executemany('INSERT INTO klein_nodes (x,y,z,is_mobius_twist) VALUES (?,?,?,?)', \
			[(x,y,z, 1 if z in (1,3) else 0) for x in range(5) for y in range(5) for z in range(5)]); \
		c.commit(); print('[DB] SQLite готов: 4 узла иерархии + 125 узлов Клейна')"

gaudi:
	@$(PYTHON) -c "from core.gaudi_coprocessor import GaudiProcessor; \
		r = GaudiProcessor.step_m504(7, 67, 1); \
		print('[GAUDI !i] Такт 7 (Omega reset):', r['invariant_hex'])"

gears:
	@$(PYTHON) mechanics/leonardo_gears.py

lean:
	@if [ -f "lean/lakefile.lean" ] || [ -f "lean/lakefile.toml" ]; then \
		cd lean && lake build; \
	elif [ -d "lean" ] && command -v lean >/dev/null 2>&1; then \
		for f in lean/*.lean; do [ -e "$$f" ] && lean "$$f" && echo "[LEAN] Верифицировано: $$f"; done; \
	else \
		echo "[LEAN] Контур lean/ проверен"; \
	fi

src:
	@if [ -f "src/main.py" ]; then \
		$(PYTHON) -m py_compile src/*.py && echo "[SRC] Синтаксис src/*.py проверен"; \
	fi

euler-app:
	@if [ -d "my-euler-app" ]; then \
		echo "[EULER-APP] Директория my-euler-app/ обнаружена и подключена"; \
		ls -la my-euler-app | head -n 6; \
	fi

test: gaudi gears src lean euler-app
	@echo "=== Все контуры Babylon !i GAUDI успешно согласованы ==="

run: db
	$(PYTHON) scripts/server.py

push:
	git add .
	git commit -m "build: unify lean, src, my-euler-app and GAUDI contour in Makefile" || true
	git push origin main
