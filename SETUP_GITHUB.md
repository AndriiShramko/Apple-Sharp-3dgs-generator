# Инструкция по загрузке на GitHub

## Шаг 1: Авторизация на GitHub

У вас есть два варианта:

### Вариант A: Использовать GitHub CLI (рекомендуется)

1. Установите GitHub CLI:
   - Windows: `winget install GitHub.cli`
   - Или скачайте с https://cli.github.com/

2. Авторизуйтесь:
```bash
gh auth login
```
   - Выберите "GitHub.com"
   - Выберите "HTTPS"
   - Выберите "Login with a web browser"
   - Подтвердите в браузере

### Вариант B: Использовать Personal Access Token

1. Создайте токен на GitHub:
   - Перейдите: https://github.com/settings/tokens
   - Нажмите "Generate new token (classic)"
   - Выберите права: `repo` (полный доступ к репозиториям)
   - Скопируйте токен

2. Настройте git:
```bash
git config --global credential.helper wincred
```

## Шаг 2: Создание репозитория

### Через GitHub CLI (если установлен):

```bash
cd E:\work\invention\Apple-Sharp-3dgs-generator
gh repo create Apple-Sharp-3dgs-generator --public --source=. --remote=origin --push
```

### Через веб-интерфейс GitHub:

1. Перейдите на https://github.com/new
2. Название репозитория: `Apple-Sharp-3dgs-generator`
3. Описание: `Professional Desktop Application for Converting Images to 3D Gaussian Splatting using Apple's SHARP Model`
4. Выберите "Public"
5. НЕ создавайте README, .gitignore или license (они уже есть)
6. Нажмите "Create repository"

## Шаг 3: Подключение и загрузка

После создания репозитория выполните:

```bash
cd E:\work\invention\Apple-Sharp-3dgs-generator

# Добавить все файлы
git add .

# Создать первый коммит
git commit -m "Initial commit: Apple SHARP 3DGS Generator - Complete desktop application"

# Подключить удаленный репозиторий (замените YOUR_USERNAME)
git remote add origin https://github.com/AndriiShramko/Apple-Sharp-3dgs-generator.git

# Загрузить код
git push -u origin main
```

Если используется ветка `master` вместо `main`:

```bash
git branch -M main
git push -u origin main
```

## Шаг 4: Проверка

Проверьте, что все загружено:
- Откройте https://github.com/AndriiShramko/Apple-Sharp-3dgs-generator
- Убедитесь, что все файлы на месте
- Проверьте README.md - он должен отображаться на главной странице

## Если возникли проблемы

### Ошибка авторизации:
```bash
# Очистить кэш credentials
git credential-manager-core erase
# Или для Windows:
git credential-manager erase
```

### Ошибка при push:
```bash
# Проверить remote
git remote -v

# Если нужно изменить URL:
git remote set-url origin https://github.com/AndriiShramko/Apple-Sharp-3dgs-generator.git
```

### Большие файлы:
Если есть проблемы с большими файлами, добавьте их в .gitignore или используйте Git LFS:
```bash
git lfs install
git lfs track "*.ply"
git lfs track "*.pt"
```

