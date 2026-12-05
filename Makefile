.PHONY: run verify

run:
python3 src/main.py

verify:
@if command -v lean >/dev/null 2>&1; then \
lean lean/Concern504.lean && echo "Lean 4: все теоремы Babylon доказаны!"; \
else \
echo "Lean 4 не установлен локально (будет проверен в CI)."; \
fi
