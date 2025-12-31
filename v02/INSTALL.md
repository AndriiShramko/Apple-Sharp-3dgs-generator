# Установка зависимостей - SHARP 3DGS Generator

## ⚠️ ВАЖНО: Перед запуском приложения установите зависимости!

### Быстрая установка:

```bash
cd v02
python -m pip install -r requirements.txt
```

### Или установите вручную:

```bash
# GUI Framework
python -m pip install flet>=0.80.0

# Core ML dependencies
python -m pip install torch>=2.0.0 numpy>=1.24.0 pillow>=10.0.0 plyfile>=0.7.4

# SHARP specific
python -m pip install gsplat>=0.1.0 timm>=0.9.0

# Utilities
python -m pip install tqdm>=4.65.0
```

### Проверка установки:

```bash
python -c "import flet; import torch; import numpy; print('All OK')"
```

### Запуск приложения:

```bash
python app.py
```

---

**Copyright 2025 ANDRII SHRAMKO**




