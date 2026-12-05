# Системный контекст и архитектура проектов (Sergey Loginov / ma555ter)

> **Инструкция для ИИ-ассистента:** Используй этот файл как единый источник правды о моей локальной среде, репозиториях GitHub и математико-программной архитектуре. Отвечай лаконично, технически точно, на русском языке. При генерации bash-скриптов учитывай возможные ограничения буфера вставки в терминале macOS (разбивай длинные скрипты на компактные блоки по 50–70 строк) и избегай прямого копирования длинных URL внутри кода (собирай их через переменные).

---

## 1. Локальное окружение и рабочая станция
* **ОС:** macOS 11.7.11 (Big Sur)
* **Редакторы и CLI:** VS Code `1.106.3`, `bash 3.2`, `git`, `python3` (3.14), `sqlite3`, `lean` / `lake` (Lean 4)
* **Локальные директории:**
  * `/Users/sergeyloginov/Babylon` — основной контур управления, БД и веб-дашборд.
  * `/Users/sergeyloginov/Euler-Kernel-OS/Euler-Kernel-OS` — операционное ядро (`apps`, `core`, `gaudi`, `models`, `verification`), подключено в `Babylon/my-euler-app/Euler-Kernel-OS` через симлинк.

---

## 2. Экосистема репозиториев GitHub (`ma555ter`)

### А. `ma555ter/Babylon` (Governance & Fractal Klein Dashboard)
* **Назначение:** Фрактальный контур управления, распределения ресурсов, реестра решений и синхронизации с операционным ядром.
* **Математическая модель:**
  * **Иерархия тактов:** `M₅₀₄ = 504 → 3 × 168 (G₁₆₈ = PSL(2,7)) → (24 ⊗ 21)`
  * **Кворум триады:** `33% + 33% + 33% + 1% (Plan B)` с порогом стратегического вето `≥ 67%`.
  * **Масштаб Фибоначчи:** каскадное распределение чистой прибыли по `F₈ = 21` (`13 → 8 → 5 → 3 → 2`).
  * **Топологический реестр:** Бутылка Клейна `5×5×5` (`125` узлов `(x, y, z)`, перекрут Мёбиуса при `z ∈ {1, 3}`).
* **Ключевые файлы репозитория:**
  * `Makefile` — единый оркестратор (`make db`, `make test`, `make run`, `make push`).
  * `index.html` + `scripts/server.py` — автономный веб-дашборд и REST API на стандартном Python (`http.server`, без внешних зависимостей), порт `8080`.
  * `db/schema.sql` + `db/babylon.db` (в `.gitignore`) — таблицы `hierarchy_nodes`, `klein_nodes`, `quorum_acts`, `fibonacci_distributions`, `gaudi_states`, `gaudi_specs`, `euler_kernel_links`.
  * `core/gaudi_coprocessor.py` — точная Python-проекция 64-байтного L1-регистра `gaudi_state` (`step_m504`, `gaudi_op_i`).
  * `scripts/euler_bridge.py` — мост синхронизации живых модулей `Euler-Kernel-OS` с ядром `GAUDI` и БД (`LIVE_OS_LINKED`).
  * `lean/Concern504.lean` — формальная верификация инварианта 504 на Lean 4.
  * `src/main.py`, `my-euler-app/src/bridge.py`, `mechanics/leonardo_gears.py`.

### Б. `ma555ter/Da-Vinchi-Gaudi` (GAUDI Processor & Mechanics)
* **Назначение:** Вычислительное ядро без условных ветвлений и внешнего наблюдателя (`!i`), механика Леонардо и архитектура Гауди.
* **Спецификация ядра (`core/gaudi_x86_64.asm`, `project_db.json`):**
  * **64-байтный L1-регистр `gaudi_state`:** `scale_idx`, `phase_z7` (`0..6`), `f_prev`, `f_curr`, `k21_acc` (Staccato mod 21), `k24_acc` (Legato mod 24), `omega_cnt` (72 сброса `Ω = 0/0` за цикл 504), `inv_flags` (`OMEGA_FLAG = 0x8000000000000000`).
  * **Вентиль `!i` (`gaudi_op_i`):** `xor` + `cmovz` (схлопывание нулевого баланса без `jmp`).
  * **Механика:** передаточное отношение `24/21 = 8/7`, сферический редуктор `504:168:24`.

### В. `Euler-Kernel-OS` (Локальный контур)
* **Назначение:** Операционная среда и нативные C/Python модули (`core/Euler-Kernel`, `models/Quantum-Field`, `models/Info-Field`), подключаемые через `ctypes` и `scripts/euler_bridge.py`.

---

## 3. Типовые команды управления в `/Users/sergeyloginov/Babylon`
* `make test` — сквозная проверка `GAUDI`, шестерён `24:21`, `src/*.py`, `lean/Concern504.lean`, БД и моста `Euler-Kernel-OS`.
* `make run` — инициализация БД и запуск веб-сервера на `http://localhost:8080`.
* `make push` — автоматический коммит и отправка изменений в ветку `main` репозитория `ma555ter/Babylon`.

## 4. Полный реестр репозиториев GitHub (`ma555ter`)

| Репозиторий | Язык | Обновлён | Описание |
| :--- | :--- | :--- | :--- |
| **Babylon** | `Python` | 2026-12-05 | A.B.V. Structure |
| **Euler-Kernel** | `Python` | 2026-12-04 | Staccato !¡ Legato |
| **Euler-Kernel-OS** | `Makefile` | 2026-12-04 | O!iS |
| **juvenile-sense** | `Assembly` | 2026-12-03 | chicken !i egg |
| **Info-Field** | `Python` | 2026-12-02 | Staccato !¡ Legato |
| **Quantum-Field** | `Python` | 2026-12-02 | Staccato !¡ Legato |
| **Information-i-Gravitation** | `HTML` | 2026-12-02 | Sapiens !i Homo |
| **Homo-Sapiens** | `Python` | 2026-12-02 | in !i yan |
| **Gaudi-Vortex-Thermodynamics** | `Python` | 2026-12-02 | the hot !i cool down |
| **Euler-Kernel-Lean4** | `Lean` | 2026-12-02 | — |
| **Da-Vinchi-Gaudi** | `HTML` | 2026-12-02 | sagrada !i familia |
| **Goryunov-Hawking-Universe** | `HTML` | 2026-12-02 | Spheres Music !i Planck Meander |
| **Mechanics** | `Assembly` | 2026-12-01 | liquid !i puzzle |
| **mc2-hv** | `Multi` | 2026-12-01 | half of eternity |
| **ma555ter** | `Multi` | 2026-11-30 | Goryunov-Hawking-Universe |
| **Information** | `Multi` | 2026-11-30 | Memory !i Rapidity |
| **FractalKlein** | `Assembly` | 2026-11-29 | — |
| **OctoVec** | `Assembly` | 2026-11-29 | Fano-Octonion & Klein Bottle Vector Search Engine in pure x86-64 AVX2 assembly |
| **redesigned-lamp** | `Multi` | 2026-11-27 | — |
| **Templates** | `Multi` | 2022-01-30 | — |
