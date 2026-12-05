# BRAIN_CONTEXT: Системный контекст и архитектура экосистемы (Sergey Loginov / ma555ter)

> **Инструкция для ИИ-ассистента:** Используй этот файл как единый источник правды о моей локальной среде, репозиториях GitHub и математико-программной архитектуре. Отвечай лаконично, технически точно, на русском языке. При генерации bash-скриптов учитывай ограничения буфера вставки в терминале macOS (разбивай длинные скрипты на компактные блоки по 50–70 строк) и избегай прямого копирования длинных URL внутри кода (собирай их через переменные).

---

## 1. Локальное окружение и рабочая станция
* **ОС:** macOS 11.7.11 (Big Sur)
* **Инструменты CLI и IDE:** VS Code `1.106.3`, `bash 3.2`, `git`, `python3` (3.14), `sqlite3`, `lean` / `lake` (Lean 4)
* **Локальные директории:**
  * `/Users/sergeyloginov/Babylon` — центральный контур управления, БД SQLite, мост интеграции и веб-дашборд.
  * `/Users/sergeyloginov/Euler-Kernel-OS/Euler-Kernel-OS` — операционное ядро (`apps`, `core`, `gaudi`, `models`, `verification`), подключено в `Babylon/my-euler-app/Euler-Kernel-OS` через симлинк.

---

## 2. Архитектурная вертикаль экосистемы GitHub (`ma555ter`, 20 репозиториев)
Все проекты объединены единым макроциклом **$M_{504} = 504 = 3 \times 168 = 21 \times 24$**, орбитой **$Z_7$**, сингулярностью **$\Omega = 0/0$** и оператором снятия выбора **`!i`** (*Staccato `!¡` Legato*).

* **L0 • Формальный базис и алгебра:**
  * `Euler-Kernel-Lean4` — формальная верификация инварианта `M₅₀₄` на Lean 4 (`Concern504.lean`).
  * `OctoVec` — движок векторного поиска на октонионах Фано (`G₁₆₈ = PSL(2,7)`) и Бутылке Клейна (чистый x86-64 AVX2 Assembly).
  * `FractalKlein` — топологическая геометрия Бутылки Клейна на Assembly.
* **L1 • Вычислительное и системное ядро:**
  * `Euler-Kernel` — базовое ритмическое ядро `Staccato !¡ Legato` (`21:24`).
  * `Euler-Kernel-OS` — операционная сборка ядра `O!iS`.
  * `Da-Vinchi-Gaudi` — процессор `GAUDI` (`core/gaudi_x86_64.asm`: 64-байтный L1-регистр `gaudi_state`, вентиль `gaudi_op_i` через `xor` + `cmovz`, 72 сброса `Ω` на цикл, передаточное отношение `24/21 = 8/7`).
* **L2 • Физические и полевые модели:**
  * `Quantum-Field`, `Info-Field`, `Gaudi-Vortex-Thermodynamics`, `Mechanics` (`liquid !i puzzle` на Assembly), `mc2-hv` (`half of eternity`).
* **L3 • Космология, информация и антропология:**
  * `Goryunov-Hawking-Universe` (`Spheres Music !i Planck Meander`), `Information-i-Gravitation` (`Sapiens !i Homo`), `Homo-Sapiens` (`in !i yan`), `Information` (`Memory !i Rapidity`), `juvenile-sense` (`chicken !i egg` на Assembly).
* **L4 • Управление, топологическая память и витрина:**
  * `Babylon` — `A.B.V. Structure`: кворум триады `33+33+33+1 (Plan B)` (порог вето `≥ 67%`), распределение Фибоначчи `F₈ = 21` (`13 → 8 → 5 → 3 → 2`), матрица Бутылки Клейна `5×5×5` (125 узлов, перекрут Мёбиуса при `z ∈ {1, 3}`).
  * `ma555ter` — главный профиль-репозиторий GitHub с навигационной картой уровней `L0–L4`.
  * *(Архив: `redesigned-lamp`, `Templates`)*.

---

## 3. Структура репозитория `Babylon` и команды управления
* `Makefile` — единый оркестратор всех контуров:
  * `make db` — инициализация `db/babylon.db` по `db/schema.sql` (`4` узла иерархии `504` + `125` узлов Клейна).
  * `make test` — сквозной аудит: `gaudi` (`step_m504`), `gears` (`24:21`), `src/*.py`, `lean/Concern504.lean` и мост `euler-app`.
  * `make run` — запуск веб-сервера на `http://localhost:8080`.
  * `make push` — автоматический коммит и пуш в `origin main`.
* `index.html` + `scripts/server.py` — локальный дашборд и REST API (`/api/state`, `/api/vote`, `/api/euler`, `/api/distribute`) на стандартном Python `http.server`.
* `core/gaudi_coprocessor.py` — побитовая Python-проекция 64-байтного L1-регистра `gaudi_state`.
* `scripts/euler_bridge.py` — живой мост (`LIVE_OS_LINKED`), синхронизирующий такты и модули `Euler-Kernel-OS` с ядром `GAUDI` и реестром Клейна.
* `db/schema.sql` + `db/babylon.db` (в `.gitignore`) — таблицы `hierarchy_nodes`, `klein_nodes`, `quorum_acts`, `fibonacci_distributions`, `gaudi_states`, `gaudi_specs`, `euler_kernel_links`, `ecosystem_repos`.

---

## 4. Закрытый контур безопасности (`ma555ter/Centurion`, Private)
* **Локальный путь:** `/Users/sergeyloginov/Centurion` (структурно симметричен `Babylon`: `Makefile`, `db/centurion.db`, `core/`, `scripts/server.py`, `index.html`, порт `8081`).
* **Вычислительное ядро:** работает на 64-байтном L1-регистре `GAUDI` (`gaudi_op_i`, `step_m504`, `OMEGA_FLAG`) с 64-байтным мастер-ключом в изолированном `vault/gaudi_master.key` (исключён из Git).
* **Функции:** аудит базы `babylon.db`, 64-битный контроль целостности исходных файлов (FIM) и 125-узловая матрица безопасности Клейна.
