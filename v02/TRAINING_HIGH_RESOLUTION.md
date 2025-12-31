# Обучение SHARP модели на разрешениях ~20K

## Анализ архитектуры SHARP

### Текущая архитектура (1536x1536):
- **ViT Encoder**: `img_size=384`, `patch_size=16`
- **SPN Encoder**: `patch_size = patch_encoder.internal_resolution()` = 384
- **Internal Resolution**: `patch_size * 4 = 384 * 4 = 1536`
- **Пирамида**: x0=1536, x1=768, x2=384 (x2 должен быть равен patch_size)

### Как изменить разрешение на ~20K:

Для разрешения **20480x20480** (20K):
- `patch_size` должен быть: **5120** (20480 / 4)
- `img_size` в ViT должен быть: **5120**
- Пирамида будет: x0=20480, x1=10240, x2=5120

## Шаги для обучения модели на 20K:

### 1. Создать новую конфигурацию ViT

Модифицировать `ml-sharp/src/sharp/models/presets/vit.py`:

```python
# Добавить новый preset
ViTPreset = Literal["dinov2l16_384", "dinov2l16_5120"]  # Новый preset

VIT_CONFIG_DICT: dict[ViTPreset, ViTConfig] = {
    "dinov2l16_384": ViTConfig(
        in_chans=3,
        embed_dim=1024,
        depth=24,
        num_heads=16,
        init_values=1e-5,
        global_pool="",
    ),
    # НОВАЯ КОНФИГУРАЦИЯ ДЛЯ 20K
    "dinov2l16_5120": ViTConfig(
        in_chans=3,
        embed_dim=1024,
        depth=24,
        num_heads=16,
        init_values=1e-5,
        global_pool="",
        img_size=5120,  # Ключевое изменение!
        patch_size=16,  # Можно оставить или увеличить
    ),
}
```

### 2. Обновить MonodepthParams

В `ml-sharp/src/sharp/models/params.py`:

```python
@dataclasses.dataclass
class MonodepthParams:
    patch_encoder_preset: ViTPreset = "dinov2l16_5120"  # Использовать новый preset
    image_encoder_preset: ViTPreset = "dinov2l16_5120"
    # ... остальные параметры
```

### 3. Проблемы и ограничения:

#### a) Предобученные веса несовместимы
- Текущая модель обучена на `img_size=384`
- Веса ViT не могут быть перенесены на `img_size=5120`
- **Нужно обучать с нуля** или использовать transfer learning

#### b) Требования к памяти:
- **20K разрешение**: 20480 x 20480 x 3 = ~1.2 GB на изображение (float32)
- **Пирамида**: x0 (20K) + x1 (10K) + x2 (5K) = огромное потребление памяти
- **Патчи**: При overlap=0.25, для x0=20K будет ~(20K/2880)^2 = ~49 патчей
- **Общий batch**: 49 + 25 + 1 = 75 патчей одновременно
- **Требуется**: 80GB+ VRAM для обучения на 20K

#### c) Время обучения:
- Один forward pass: ~10-30 секунд на 20K (на RTX 4090)
- Одна эпоха на датасете: часы/дни
- Полное обучение: недели/месяцы

### 4. Альтернативные подходы:

#### Вариант A: Многоуровневая обработка (Multi-scale)
Вместо одного 20K изображения:
1. Обучить модель на 1536x1536 (как сейчас)
2. Использовать post-processing для увеличения детализации
3. Применить super-resolution к выходным гауссианам

#### Вариант B: Progressive Training
1. Обучить на 1536x1536
2. Fine-tune на 3072x3072 (patch_size=768)
3. Fine-tune на 6144x6144 (patch_size=1536)
4. Fine-tune на 12288x12288 (patch_size=3072)
5. Fine-tune на 20480x20480 (patch_size=5120)

#### Вариант C: Patch-based Training
1. Разбить 20K изображение на патчи 1536x1536
2. Обучить модель на патчах
3. Объединить результаты

### 5. Код для создания модели с высоким разрешением:

```python
from sharp.models import create_predictor, PredictorParams
from sharp.models.presets.vit import ViTConfig, VIT_CONFIG_DICT

# Создать кастомную конфигурацию
custom_vit_config = ViTConfig(
    in_chans=3,
    embed_dim=1024,
    depth=24,
    num_heads=16,
    init_values=1e-5,
    global_pool="",
    img_size=5120,  # Для 20K разрешения
    patch_size=16,
)

# Создать параметры предсказателя
params = PredictorParams()
params.monodepth_params.patch_encoder_preset = None  # Использовать кастомный
params.monodepth_params.image_encoder_preset = None

# Создать модель (нужно будет модифицировать create_predictor)
# predictor = create_predictor_with_custom_vit(params, custom_vit_config)
```

### 6. Рекомендации:

1. **Начните с меньших разрешений**: 3072, 6144, 12288
2. **Используйте gradient checkpointing**: Экономит память
3. **Используйте mixed precision training**: FP16/BF16
4. **Рассмотрите distributed training**: Multi-GPU
5. **Используйте большой batch size**: Но с учетом памяти

### 7. Ограничения текущего репозитория:

- **Нет готового кода для обучения**: Только inference
- **Нет training loop**: Нужно написать свой
- **Нет loss functions**: Нужно определить метрики
- **Нет dataset loaders**: Нужно создать свой

### 8. Что нужно для обучения:

1. **Датасет**: Пары изображений с разными ракурсами
2. **Loss function**: Reconstruction loss, perceptual loss
3. **Training loop**: PyTorch training script
4. **Validation**: Метрики качества (LPIPS, PSNR, SSIM)
5. **Много GPU**: Для 20K разрешения нужны кластеры GPU

## Вывод:

**Технически возможно**, но требует:
- Модификации архитектуры (изменение img_size в ViT)
- Обучения с нуля (предобученные веса несовместимы)
- Огромных ресурсов (80GB+ VRAM, кластеры GPU)
- Написания training code (его нет в репозитории)

**Практически**: Лучше использовать progressive training или multi-scale подход.

