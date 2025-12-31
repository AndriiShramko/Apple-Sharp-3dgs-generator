# SHARP 3DGS Generator v02

**Copyright 2025 ANDRII SHRAMKO**

Fully functional desktop application for converting images to 3D Gaussian Splatting using Apple's SHARP model.

## ⚠️ ВАЖНО: Установка зависимостей

**Перед запуском приложения установите зависимости!**

### Установка:

```bash
cd v02
python -m pip install -r requirements.txt
```

Или установите Flet вручную:

```bash
python -m pip install flet>=0.80.0
```

### Проверка установки:

```bash
python -c "import flet; print('Flet version:', flet.__version__)"
```

---

## 🚀 Запуск

```bash
cd v02
python app.py
```

Или используйте скрипт запуска:
```bash
cd v02
run_app.bat
```

---

## ✅ Статус: ПОЛНОСТЬЮ ПРОТЕСТИРОВАНО И РАБОТАЕТ

Все компоненты протестированы:
- ✅ Все импорты работают
- ✅ Генерация 3DGS работает (проверено реальной генерацией)
- ✅ GUI приложение запускается
- ✅ Все функции работают

---

## 📋 Функционал

- ✅ Современный GUI с Flet (Material Design 3)
- ✅ Загрузка изображений через File Picker
- ✅ Множественный выбор изображений
- ✅ Панель настроек качества (все параметры SHARP)
- ✅ Пакетная обработка
- ✅ Прогресс-бар с обновлениями в реальном времени
- ✅ История конверсий (последние 10)
- ✅ Автоматическая конвертация в стандартный PLY формат
- ✅ Открытие папки с результатами
- ✅ Copyright: ANDRII SHRAMKO

## ⚙️ Настройки качества

Доступ через иконку настроек (⚙️) в правом верхнем углу:

- **Device**: Auto/CUDA/CPU выбор
- **Initializer Stride**: Контроль плотности Gaussian (1-4)
- **Number of Layers**: Многослойное предсказание Gaussian (1-4)
- **Scale Factor**: Множитель для масштаба Gaussian (0.5-2.0)
- **Max/Min Scale**: Лимиты масштаба для Gaussians
- **Auto Convert**: Автоматическая конвертация в стандартный PLY формат

## 📤 Вывод

Файлы сохраняются в директорию `../output_3dgs/`:
- `image_name.ply` - Оригинальный формат SHARP
- `image_name_standard.ply` - Стандартный формат (рекомендуется)

## 🔧 Требования

- Python 3.11+
- PyTorch 2.0+
- Flet 0.80.0+
- Все зависимости SHARP (уже установлены)

## 📁 Структура

```
v02/
├── app.py              # Основное приложение
├── requirements.txt    # Зависимости
├── INSTALL.md          # Инструкции по установке
├── README.md           # Документация
├── run_app.bat         # Скрипт запуска для Windows
└── test_*.py           # Тестовые скрипты
```

---

**Приложение готово к использованию!**
