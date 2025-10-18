# 🎰 Telegram Casino Bot - GitHub Pages Mini App

Telegram бот с рулеткой и веб-мини-приложением, развернутым через GitHub Pages.

## 🌐 Live Demo

**Mini App:** [https://your-username.github.io/casino-bot](https://your-username.github.io/casino-bot)

## 🚀 Быстрый старт

### 1. Создайте репозиторий на GitHub
1. Перейдите на GitHub.com
2. Нажмите "New repository"
3. Название: `casino-bot` (или любое другое)
4. Сделайте публичным (Public)
5. Создайте репозиторий

### 2. Загрузите файлы
```bash
git init
git add .
git commit -m "Initial commit"
git branch -M main
git remote add origin https://github.com/your-username/casino-bot.git
git push -u origin main
```

### 3. Включите GitHub Pages
1. Перейдите в Settings → Pages
2. Source: Deploy from a branch
3. Branch: main
4. Folder: / (root)
5. Нажмите Save

### 4. Обновите URL в коде
В файле `bot_github_miniapp.py` замените:
```python
GITHUB_PAGES_URL = "https://your-username.github.io/casino-bot"
```
на ваш реальный URL

### 5. Запустите бота
```bash
python bot_github_miniapp.py
```

## 📁 Структура проекта

```
casino-bot/
├── index.html              # Mini App (GitHub Pages)
├── bot_github_miniapp.py  # Бот с GitHub Pages URL
├── requirements.txt        # Зависимости
├── .env                    # Токен бота
└── README.md              # Документация
```

## 🔧 Настройка

### GitHub Pages
1. **Создайте репозиторий** на GitHub
2. **Загрузите файлы** в репозиторий
3. **Включите Pages** в настройках
4. **Получите URL** вида: `https://username.github.io/repository-name`

### Telegram Bot
1. **Создайте бота** через @BotFather
2. **Получите токен** и добавьте в `.env`
3. **Обновите URL** в `bot_github_miniapp.py`
4. **Запустите бота**

## 🎯 Возможности

- **🎰 Рулетка** - крутите и выигрывайте звезды
- **⭐ Система звезд** - накапливайте и тратьте
- **🎁 Подарки** - обменивайте звезды на подарки
- **🌐 Mini App** - веб-интерфейс через GitHub Pages
- **📱 Telegram Integration** - полная интеграция с Telegram

## 🛠️ Разработка

### Локальная разработка
```bash
# Запуск локальной версии
python bot_local_miniapp.py
# Mini App: http://localhost:5000/miniapp
```

### Продакшен
```bash
# Запуск с GitHub Pages
python bot_github_miniapp.py
# Mini App: https://your-username.github.io/casino-bot
```

## 📝 Лицензия

MIT License - используйте свободно!

## 🤝 Поддержка

Если у вас возникли вопросы:
1. Создайте Issue в репозитории
2. Обратитесь к документации Telegram Bot API
3. Проверьте настройки GitHub Pages

---

**Удачной разработки! 🚀**
