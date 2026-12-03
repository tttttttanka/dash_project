# Dash App

Веб-приложение для автоматизации параметрических расчетов с визуализацией результатов и хранением истории запусков.

Приложение позволяет:
- собирать и запускать workflow из блоков на canvas;
- загружать файл параметров;
- настраивать диапазоны значений через слайдеры;
- генерировать серии расчетов;
- запускать расчёты в фоновом потоке последовательно (параллельный запуск серий пока не реализован);
- смотреть лог выполнения в реальном времени;
- анализировать результаты в таблицах и графиках (2D/3D);
- экспортировать данные в CSV.

## Структура проекта

```text
dash_project/
├── prilozhenie.py          # точка входа: собирает Dash-приложение
├── frontend/               # пользовательский интерфейс
│  ├── maket.py             # структура страницы
│  ├── komponenty.py        # таблицы, формы и графики
│  ├── callbacks/           # обработчики действий пользователя
│  └── assets/              # CSS-стили
├── backend/                # логика приложения и расчётов
│  ├── zadacha.py           # действия workflow-блоков
│  ├── models/              # входные модели APDL
│  └── services/            # выполнение workflow, параметры, история и файлы
│     └── cae_solver.py     # запуск APDL через caeproject
├── requirements.txt        # Python-зависимости
├── param_config.txt        # пример входного файла параметров
├── runs/                   # сохраненные результаты расчетов
└── electron-app/           # Electron-обертка (desktop-версия)
   ├── main.js
   └── package.json
```

Примечание: Dash-callbacks написаны на Python и выполняются на сервере; папка `frontend/callbacks/` связывает события интерфейса с сервисами. Основной расчёт запускается кнопкой «Запустить расчёты»; canvas workflow пока содержит демонстрационные блоки. Оформление находится в `frontend/assets/style.css`.

## Требования

- Python 3.12+
- pip
- Dash 4.2+ и dash-flows (устанавливаются из `requirements.txt`)
- ANSYS MAPDL 2026 R1 для реального запуска расчётов
- Node.js 14+ (только для Electron-версии)

Пакет `caeproject` устанавливается в editable-режиме из соседней папки
`..\caeproject`. Оба репозитория должны находиться рядом. Запуск MAPDL
настроен для Windows; сервер лицензий ANSYS должен быть доступен.

## Пошаговый запуск (Windows, PowerShell)

### 1) Перейти в папку приложения

```powershell
cd "C:\Users\tanya\Desktop\3 курс\dash_project"
```

### 2) Создать виртуальное окружение

```powershell
python -m venv .venv
```

### 3) Активировать виртуальное окружение

```powershell
.\.venv\Scripts\Activate.ps1
```

Если видишь ошибку про `running scripts is disabled`, выполни для текущего окна PowerShell:

```powershell
Set-ExecutionPolicy -Scope Process -ExecutionPolicy Bypass
.\.venv\Scripts\Activate.ps1
```

### 4) Установить зависимости

```powershell
python -m pip install --upgrade pip
pip install -r requirements.txt
```

### 5) Настроить ANSYS MAPDL

В `ansys261_dir` укажите каталог установленного ANSYS, из которого доступен
`bin\winx64\ansys261.exe`. Пример для текущего окна PowerShell:

```powershell
$env:ansys261_dir = "C:\Program Files\ANSYS Inc\v261"
```

Для постоянного использования переменную можно добавить в переменные среды
Windows. Проверьте путь командой:

```powershell
Test-Path "$env:ansys261_dir\bin\winx64\ansys261.exe"
```

### 6) Запустить веб-приложение

```powershell
python prilozhenie.py
```

После запуска открой в браузере:

- http://127.0.0.1:8050

## Пошаговый запуск (Linux/macOS)

Веб-интерфейс можно запустить на Linux/macOS, но текущая интеграция расчётов
использует Windows-исполняемый файл MAPDL и доступна только на Windows.

```bash
cd /path/to/dash_project
python3 -m venv .venv
source .venv/bin/activate
python -m pip install --upgrade pip
pip install -r requirements.txt
python prilozhenie.py
```

## Запуск desktop-версии (Electron)

Запускается после того, как Python-часть проекта настроена.

```powershell
cd "C:\Users\tanya\Desktop\3 курс\dash_project\electron-app"
npm install
npm start
```

## Формат файла параметров

Для текущей демонстрационной APDL-модели задаются размер стороны `H1` и
величина сжатия `U` в метрах:

```text
H1 = 0.1
U = 0.01
```

При запуске каждая серия создаётся как отдельный case в папке `runs`. Модель
`backend/models/square_compression.inp` рассчитывает напряжение `S`; CSV с
`H1`, `U` и `S` попадает в историю приложения. Серии выполняются
последовательно, чтобы не запрашивать несколько лицензий MAPDL одновременно.

## Как пользоваться приложением

1. Загрузить файл параметров (например, `param_config.txt`).
2. Настроить диапазоны и число интервалов.
3. Нажать `Сгенерировать серии`.
4. Нажать `Запустить расчеты`.
5. Смотреть лог выполнения, таблицу истории и графики.
6. При необходимости нажать `Сохранить результаты` для экспорта CSV.

## Технологии

- Backend: Python, Dash
- Frontend/графики: Plotly, dash-flows (React Flow)
- Desktop: Electron.js
- Хранение результатов: CSV

## Контакты

Лопатина Татьяна: `tanya.lopatina.05@list.ru`