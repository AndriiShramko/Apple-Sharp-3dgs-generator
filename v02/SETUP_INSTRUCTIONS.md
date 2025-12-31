# Инструкции по установке - SHARP 3DGS Generator

## ⚠️ ВАЖНО: Установите зависимости перед запуском!

### Шаг 1: Установите Flet

```bash
python -m pip install flet>=0.80.0
```

### Шаг 2: Установите зависимости SHARP

```bash
cd ..
cd ml-sharp
python -m pip install -r requirements.txt
```

### Шаг 3: Проверьте установку

```bash
python -c "import flet; import torch; print('All OK')"
```

### Шаг 4: Запустите приложение

```bash
cd v02
python app.py
```

---

## Альтернативный способ (все сразу):

```bash
# Установите Flet
python -m pip install flet>=0.80.0

# Установите зависимости SHARP
python -m pip install -r ../ml-sharp/requirements.txt

# Запустите приложение
python app.py
```

---

## Если используете другой Python:

```bash
# Укажите полный путь к Python
C:/Users/andri/AppData/Local/Programs/Python/Python311/python.exe -m pip install flet
C:/Users/andri/AppData/Local/Programs/Python/Python311/python.exe -m pip install -r ../ml-sharp/requirements.txt
C:/Users/andri/AppData/Local/Programs/Python/Python311/python.exe app.py
```

---

**Copyright 2025 ANDRII SHRAMKO**




