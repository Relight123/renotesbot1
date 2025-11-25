import os
import json
import re
import tempfile
import requests
from datetime import datetime
from urllib.parse import urlparse, parse_qs
from telegram import Update, InlineKeyboardButton, InlineKeyboardMarkup
from telegram.ext import Application, CommandHandler, MessageHandler, CallbackQueryHandler, filters, ContextTypes
from bs4 import BeautifulSoup
import yt_dlp

# Токен бота (получите у @BotFather в Telegram)
BOT_TOKEN = os.getenv('BOT_TOKEN', '8428478556:AAHswx1NJXp4MZcP8S6eCl9clJgCgU9KLBo')

# Файл для хранения заметок
NOTES_FILE = 'notes.json'

# Состояния пользователей для обработки ввода
user_states = {}

# Предустановленные категории
DEFAULT_CATEGORIES = ['📝 Работа', '🛒 Покупки', '💡 Идеи', '📚 Учеба', '🏠 Дом', '❤️ Личное', '🎯 Задачи', '📅 События']

# Поддерживаемые домены для скачивания изображений
IMAGE_DOMAINS = [
    'instagram.com', 'www.instagram.com',
    'twitter.com', 'www.twitter.com', 'x.com', 'www.x.com',
    'vk.com', 'www.vk.com',
    't.me', 'telegram.me',
    'pinterest.com', 'www.pinterest.com',
    'reddit.com', 'www.reddit.com',
    'imgur.com', 'www.imgur.com'
]

# User-Agent для запросов
HEADERS = {
    'User-Agent': 'Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/91.0.4472.124 Safari/537.36'
}


def load_notes():
    """Загружает заметки из файла"""
    if os.path.exists(NOTES_FILE):
        try:
            with open(NOTES_FILE, 'r', encoding='utf-8') as f:
                return json.load(f)
        except:
            return {}
    return {}


def save_notes(notes):
    """Сохраняет заметки в файл"""
    with open(NOTES_FILE, 'w', encoding='utf-8') as f:
        json.dump(notes, f, ensure_ascii=False, indent=2)


def is_url(text):
    """Проверяет, является ли текст URL"""
    try:
        result = urlparse(text)
        return all([result.scheme, result.netloc])
    except:
        return False


def is_image_url(url):
    """Проверяет, является ли URL ссылкой на изображение из поддерживаемых источников"""
    try:
        parsed = urlparse(url)
        domain = parsed.netloc.lower().replace('www.', '')
        return any(supported in domain for supported in IMAGE_DOMAINS)
    except:
        return False


def is_soundcloud_url(url):
    """Проверяет, является ли URL ссылкой на SoundCloud"""
    try:
        parsed = urlparse(url)
        domain = parsed.netloc.lower()
        return 'soundcloud.com' in domain
    except:
        return False


async def download_image_from_url(url, update: Update):
    """Скачивает изображение по URL"""
    try:
        # Прямая ссылка на изображение
        if url.lower().endswith(('.jpg', '.jpeg', '.png', '.gif', '.webp', '.bmp')):
            response = requests.get(url, headers=HEADERS, stream=True, timeout=30)
            if response.status_code == 200:
                with tempfile.NamedTemporaryFile(delete=False, suffix='.jpg') as tmp_file:
                    for chunk in response.iter_content(chunk_size=8192):
                        tmp_file.write(chunk)
                    tmp_file_path = tmp_file.name
                
                await update.message.reply_photo(photo=open(tmp_file_path, 'rb'))
                os.unlink(tmp_file_path)
                return True
        
        # Instagram
        if 'instagram.com' in url.lower():
            # Пытаемся получить изображение из Open Graph
            response = requests.get(url, headers=HEADERS, timeout=30)
            soup = BeautifulSoup(response.text, 'html.parser')
            
            # Ищем meta теги с изображением
            og_image = soup.find('meta', property='og:image')
            if og_image and og_image.get('content'):
                img_url = og_image['content']
                img_response = requests.get(img_url, headers=HEADERS, stream=True, timeout=30)
                if img_response.status_code == 200:
                    with tempfile.NamedTemporaryFile(delete=False, suffix='.jpg') as tmp_file:
                        for chunk in img_response.iter_content(chunk_size=8192):
                            tmp_file.write(chunk)
                        tmp_file_path = tmp_file.name
                    
                    await update.message.reply_photo(photo=open(tmp_file_path, 'rb'))
                    os.unlink(tmp_file_path)
                    return True
        
        # Twitter/X
        if 'twitter.com' in url.lower() or 'x.com' in url.lower():
            response = requests.get(url, headers=HEADERS, timeout=30)
            soup = BeautifulSoup(response.text, 'html.parser')
            
            og_image = soup.find('meta', property='og:image')
            if og_image and og_image.get('content'):
                img_url = og_image['content']
                img_response = requests.get(img_url, headers=HEADERS, stream=True, timeout=30)
                if img_response.status_code == 200:
                    with tempfile.NamedTemporaryFile(delete=False, suffix='.jpg') as tmp_file:
                        for chunk in img_response.iter_content(chunk_size=8192):
                            tmp_file.write(chunk)
                        tmp_file_path = tmp_file.name
                    
                    await update.message.reply_photo(photo=open(tmp_file_path, 'rb'))
                    os.unlink(tmp_file_path)
                    return True
        
        # VK
        if 'vk.com' in url.lower():
            response = requests.get(url, headers=HEADERS, timeout=30)
            soup = BeautifulSoup(response.text, 'html.parser')
            
            og_image = soup.find('meta', property='og:image')
            if og_image and og_image.get('content'):
                img_url = og_image['content']
                img_response = requests.get(img_url, headers=HEADERS, stream=True, timeout=30)
                if img_response.status_code == 200:
                    with tempfile.NamedTemporaryFile(delete=False, suffix='.jpg') as tmp_file:
                        for chunk in img_response.iter_content(chunk_size=8192):
                            tmp_file.write(chunk)
                        tmp_file_path = tmp_file.name
                    
                    await update.message.reply_photo(photo=open(tmp_file_path, 'rb'))
                    os.unlink(tmp_file_path)
                    return True
        
        # Общий метод для других сайтов
        response = requests.get(url, headers=HEADERS, timeout=30)
        soup = BeautifulSoup(response.text, 'html.parser')
        
        og_image = soup.find('meta', property='og:image')
        if og_image and og_image.get('content'):
            img_url = og_image['content']
            img_response = requests.get(img_url, headers=HEADERS, stream=True, timeout=30)
            if img_response.status_code == 200:
                with tempfile.NamedTemporaryFile(delete=False, suffix='.jpg') as tmp_file:
                    for chunk in img_response.iter_content(chunk_size=8192):
                        tmp_file.write(chunk)
                    tmp_file_path = tmp_file.name
                
                await update.message.reply_photo(photo=open(tmp_file_path, 'rb'))
                os.unlink(tmp_file_path)
                return True
        
        return False
    except Exception as e:
        print(f"Ошибка при скачивании изображения: {e}")
        return False


async def download_music_from_soundcloud(url, update: Update):
    """Скачивает музыку из SoundCloud"""
    try:
        await update.message.reply_text("🎵 Начинаю скачивание музыки из SoundCloud...")
        
        ydl_opts = {
            'format': 'bestaudio/best',
            'outtmpl': os.path.join(tempfile.gettempdir(), '%(title)s.%(ext)s'),
            'quiet': True,
            'no_warnings': True,
        }
        
        with yt_dlp.YoutubeDL(ydl_opts) as ydl:
            # Получаем информацию о треке
            info = ydl.extract_info(url, download=False)
            title = info.get('title', 'Unknown')
            duration = info.get('duration', 0)
            
            # Скачиваем
            ydl.download([url])
            
            # Ищем скачанный файл
            temp_dir = tempfile.gettempdir()
            files = [f for f in os.listdir(temp_dir) if f.startswith(title[:20])]
            
            if files:
                file_path = os.path.join(temp_dir, files[0])
                
                # Отправляем аудио файл
                with open(file_path, 'rb') as audio_file:
                    await update.message.reply_audio(
                        audio=audio_file,
                        title=title,
                        duration=int(duration) if duration else None
                    )
                
                # Удаляем временный файл
                os.unlink(file_path)
                await update.message.reply_text("✅ Музыка успешно скачана!")
                return True
            else:
                await update.message.reply_text("❌ Не удалось найти скачанный файл.")
                return False
                
    except Exception as e:
        error_msg = str(e)
        if "Private" in error_msg or "private" in error_msg:
            await update.message.reply_text("❌ Этот трек приватный или недоступен.")
        elif "Not Found" in error_msg or "not found" in error_msg:
            await update.message.reply_text("❌ Трек не найден. Проверьте ссылку.")
        else:
            await update.message.reply_text(f"❌ Ошибка при скачивании: {error_msg[:200]}")
        return False


def get_main_menu():
    """Создает главное меню с кнопками"""
    keyboard = [
        [InlineKeyboardButton("📝 Создать заметку", callback_data="new_note")],
        [
            InlineKeyboardButton("📋 Мои заметки", callback_data="list_notes"),
            InlineKeyboardButton("⭐ Избранное", callback_data="favorites")
        ],
        [
            InlineKeyboardButton("🔍 Поиск", callback_data="search_notes"),
            InlineKeyboardButton("📁 Категории", callback_data="categories")
        ],
        [
            InlineKeyboardButton("📦 Архив", callback_data="archive"),
            InlineKeyboardButton("📊 Статистика", callback_data="stats")
        ],
        [
            InlineKeyboardButton("💾 Экспорт", callback_data="export"),
            InlineKeyboardButton("❓ Помощь", callback_data="help")
        ],
        [
            InlineKeyboardButton("🖼️ Скачать изображение", callback_data="download_image"),
            InlineKeyboardButton("🎵 Скачать музыку", callback_data="download_music")
        ]
    ]
    return InlineKeyboardMarkup(keyboard)


def get_category_keyboard():
    """Создает клавиатуру с категориями"""
    keyboard = []
    # Создаем кнопки по 2 в ряд
    for i in range(0, len(DEFAULT_CATEGORIES), 2):
        row = [InlineKeyboardButton(DEFAULT_CATEGORIES[i], callback_data=f"cat_{DEFAULT_CATEGORIES[i]}")]
        if i + 1 < len(DEFAULT_CATEGORIES):
            row.append(InlineKeyboardButton(DEFAULT_CATEGORIES[i+1], callback_data=f"cat_{DEFAULT_CATEGORIES[i+1]}"))
        keyboard.append(row)
    keyboard.append([InlineKeyboardButton("➕ Без категории", callback_data="cat_none")])
    keyboard.append([InlineKeyboardButton("◀️ Назад", callback_data="main_menu")])
    return InlineKeyboardMarkup(keyboard)


def get_note_actions_keyboard(note_id, is_favorite=False, is_archived=False):
    """Создает кнопки действий для заметки"""
    keyboard = [
        [
            InlineKeyboardButton("✏️ Редактировать", callback_data=f"edit_{note_id}"),
            InlineKeyboardButton("🏷️ Категория", callback_data=f"set_cat_{note_id}")
        ],
        [
            InlineKeyboardButton("⭐ Избранное" if not is_favorite else "⭐ В избранном", callback_data=f"fav_{note_id}"),
            InlineKeyboardButton("📦 Архивировать" if not is_archived else "📦 В архиве", callback_data=f"arch_{note_id}")
        ],
        [
            InlineKeyboardButton("🗑️ Удалить", callback_data=f"delete_{note_id}")
        ],
        [InlineKeyboardButton("◀️ Назад к списку", callback_data="list_notes")]
    ]
    return InlineKeyboardMarkup(keyboard)


async def start(update: Update, context: ContextTypes.DEFAULT_TYPE):
    """Обработчик команды /start"""
    user = update.effective_user
    welcome_message = f"""
👋 Привет, {user.first_name}!

🤖 Я универсальный бот с множеством функций!

✨ Возможности:

📝 **Заметки:**
• Создание и управление заметками
• ⭐ Избранные заметки
• 🏷️ Категории и теги
• 📦 Архивирование
• 🔍 Поиск и фильтрация
• 📊 Статистика

🖼️ **Скачивание изображений:**
• Instagram, Twitter/X, VK
• Telegram, Pinterest, Reddit
• Imgur и другие

🎵 **Скачивание музыки:**
• SoundCloud

Просто отправь мне:
• Текст → создастся заметка
• Ссылку на изображение → скачается
• Ссылку на SoundCloud → скачается музыка
    """
    await update.message.reply_text(
        welcome_message,
        reply_markup=get_main_menu()
    )


async def help_command(update: Update, context: ContextTypes.DEFAULT_TYPE):
    """Обработчик команды /help"""
    help_text = """
📚 Справка по использованию бота:

🔹 **Создание заметки:**
• Нажми "📝 Создать заметку"
• Или просто отправь текст сообщением
• Можно выбрать категорию при создании

🔹 **Управление заметками:**
• ⭐ Добавь в избранное важные заметки
• 🏷️ Назначь категорию для организации
• 📦 Архивируй старые заметки
• ✏️ Редактируй и 🗑️ удаляй

🔹 **Просмотр:**
• 📋 Все заметки с пагинацией
• ⭐ Только избранные
• 📁 По категориям
• 📦 Архивные заметки

🔹 **Дополнительно:**
• 🔍 Поиск по тексту
• 💾 Экспорт всех заметок
• 📊 Подробная статистика

🖼️ **Скачивание изображений:**
• Нажми "🖼️ Скачать изображение"
• Отправь ссылку на пост из Instagram, Twitter, VK и др.
• Или прямую ссылку на изображение

🎵 **Скачивание музыки:**
• Нажми "🎵 Скачать музыку"
• Отправь ссылку на трек из SoundCloud

💡 **Совет:** Просто отправь ссылку - бот автоматически определит тип!
    """
    keyboard = [[InlineKeyboardButton("🏠 Главное меню", callback_data="main_menu")]]
    await update.message.reply_text(
        help_text,
        reply_markup=InlineKeyboardMarkup(keyboard),
        parse_mode='Markdown'
    )


async def button_callback(update: Update, context: ContextTypes.DEFAULT_TYPE):
    """Обработчик нажатий на кнопки"""
    query = update.callback_query
    await query.answer()
    
    user_id = str(update.effective_user.id)
    data = query.data
    
    if data == "main_menu":
        user = update.effective_user
        await query.edit_message_text(
            f"🏠 Главное меню\n\nВыберите действие:",
            reply_markup=get_main_menu()
        )
    
    elif data == "new_note":
        user_states[user_id] = "waiting_for_note"
        await query.edit_message_text(
            "📝 Создание новой заметки\n\nОтправьте текст заметки:\n\n(После создания можно будет выбрать категорию)",
            reply_markup=InlineKeyboardMarkup([[InlineKeyboardButton("❌ Отмена", callback_data="main_menu")]])
        )
    
    elif data == "list_notes":
        await show_notes_list(query, user_id, page=0, filter_type="all")
    
    elif data == "favorites":
        await show_notes_list(query, user_id, page=0, filter_type="favorites")
    
    elif data == "archive":
        await show_notes_list(query, user_id, page=0, filter_type="archived")
    
    elif data == "categories":
        await show_categories_menu(query, user_id)
    
    elif data == "search_notes":
        user_states[user_id] = "waiting_for_search"
        await query.edit_message_text(
            "🔍 Поиск заметок\n\nВведите ключевое слово для поиска:",
            reply_markup=InlineKeyboardMarkup([[InlineKeyboardButton("❌ Отмена", callback_data="main_menu")]])
        )
    
    elif data == "stats":
        await show_stats(query, user_id)
    
    elif data == "export":
        await export_notes(query, user_id)
    
    elif data == "download_image":
        user_states[user_id] = "waiting_for_image_url"
        await query.edit_message_text(
            "🖼️ Скачивание изображения\n\nОтправьте ссылку на изображение из:\n"
            "• Instagram\n• Twitter/X\n• VK\n• Telegram\n• Pinterest\n• Reddit\n• Imgur\n\n"
            "Или прямую ссылку на изображение (.jpg, .png, .gif)",
            reply_markup=InlineKeyboardMarkup([[InlineKeyboardButton("❌ Отмена", callback_data="main_menu")]])
        )
    
    elif data == "download_music":
        user_states[user_id] = "waiting_for_music_url"
        await query.edit_message_text(
            "🎵 Скачивание музыки из SoundCloud\n\nОтправьте ссылку на трек из SoundCloud:",
            reply_markup=InlineKeyboardMarkup([[InlineKeyboardButton("❌ Отмена", callback_data="main_menu")]])
        )
    
    elif data == "help":
        help_text = """
📚 Справка по использованию бота:

🔹 **Создание заметки:**
• Нажми "📝 Создать заметку"
• Или просто отправь текст сообщением

🔹 **Управление:**
• ⭐ Избранное
• 🏷️ Категории
• 📦 Архив

💡 Используй кнопки для удобной навигации!
        """
        keyboard = [[InlineKeyboardButton("🏠 Главное меню", callback_data="main_menu")]]
        await query.edit_message_text(
            help_text,
            reply_markup=InlineKeyboardMarkup(keyboard)
        )
    
    elif data.startswith("note_"):
        note_id = int(data.split("_")[1])
        await show_note_detail(query, user_id, note_id)
    
    elif data.startswith("delete_"):
        note_id = int(data.split("_")[1])
        await delete_note_by_id(query, user_id, note_id)
    
    elif data.startswith("edit_"):
        note_id = int(data.split("_")[1])
        user_states[user_id] = f"editing_{note_id}"
        await query.edit_message_text(
            f"✏️ Редактирование заметки #{note_id}\n\nОтправьте новый текст:",
            reply_markup=InlineKeyboardMarkup([[InlineKeyboardButton("❌ Отмена", callback_data=f"note_{note_id}")]])
        )
    
    elif data.startswith("fav_"):
        note_id = int(data.split("_")[1])
        await toggle_favorite(query, user_id, note_id)
    
    elif data.startswith("arch_"):
        note_id = int(data.split("_")[1])
        await toggle_archive(query, user_id, note_id)
    
    elif data.startswith("set_cat_"):
        note_id = int(data.split("_")[2])
        user_states[user_id] = f"setting_category_{note_id}"
        await query.edit_message_text(
            f"🏷️ Выберите категорию для заметки #{note_id}:",
            reply_markup=get_category_keyboard()
        )
    
    elif data.startswith("cat_"):
        category = data[4:]  # Убираем префикс "cat_"
        if user_id in user_states and user_states[user_id].startswith("setting_category_"):
            note_id = int(user_states[user_id].split("_")[2])
            await set_note_category(query, user_id, note_id, category)
        else:
            # Просмотр заметок по категории
            await show_notes_list(query, user_id, page=0, filter_type="category", category=category)
    
    elif data.startswith("page_"):
        parts = data.split("_")
        page = int(parts[1])
        filter_type = parts[2] if len(parts) > 2 else "all"
        category = parts[3] if len(parts) > 3 else None
        await show_notes_list(query, user_id, page=page, filter_type=filter_type, category=category)


async def show_categories_menu(query, user_id):
    """Показывает меню категорий"""
    notes = load_notes()
    user_notes = notes.get(user_id, [])
    
    # Подсчитываем заметки по категориям
    category_counts = {}
    for note in user_notes:
        cat = note.get('category', 'Без категории')
        category_counts[cat] = category_counts.get(cat, 0) + 1
    
    message = "📁 Категории заметок\n\n"
    for cat in DEFAULT_CATEGORIES:
        count = category_counts.get(cat, 0)
        if count > 0:
            message += f"{cat}: {count} заметок\n"
    
    if category_counts.get('Без категории', 0) > 0:
        message += f"\n➕ Без категории: {category_counts['Без категории']} заметок"
    
    keyboard = []
    for i in range(0, len(DEFAULT_CATEGORIES), 2):
        row = [InlineKeyboardButton(DEFAULT_CATEGORIES[i], callback_data=f"cat_{DEFAULT_CATEGORIES[i]}")]
        if i + 1 < len(DEFAULT_CATEGORIES):
            row.append(InlineKeyboardButton(DEFAULT_CATEGORIES[i+1], callback_data=f"cat_{DEFAULT_CATEGORIES[i+1]}"))
        keyboard.append(row)
    
    if category_counts.get('Без категории', 0) > 0:
        keyboard.append([InlineKeyboardButton("➕ Без категории", callback_data="cat_none")])
    
    keyboard.append([InlineKeyboardButton("🏠 Главное меню", callback_data="main_menu")])
    
    await query.edit_message_text(
        message,
        reply_markup=InlineKeyboardMarkup(keyboard)
    )


async def show_notes_list(query, user_id, page=0, filter_type="all", category=None):
    """Показывает список заметок с пагинацией и фильтрацией"""
    notes = load_notes()
    
    if user_id not in notes or len(notes[user_id]) == 0:
        keyboard = [[InlineKeyboardButton("🏠 Главное меню", callback_data="main_menu")]]
        await query.edit_message_text(
            "📭 У вас пока нет заметок.\n\nНажмите кнопку ниже, чтобы создать первую заметку!",
            reply_markup=InlineKeyboardMarkup(keyboard)
        )
        return
    
    user_notes = notes[user_id]
    
    # Применяем фильтры
    if filter_type == "favorites":
        user_notes = [n for n in user_notes if n.get('favorite', False) and not n.get('archived', False)]
        title = "⭐ Избранные заметки"
    elif filter_type == "archived":
        user_notes = [n for n in user_notes if n.get('archived', False)]
        title = "📦 Архивные заметки"
    elif filter_type == "category":
        user_notes = [n for n in user_notes if n.get('category', 'Без категории') == category and not n.get('archived', False)]
        title = f"📁 {category if category != 'none' else 'Без категории'}"
    else:
        user_notes = [n for n in user_notes if not n.get('archived', False)]
        title = "📋 Ваши заметки"
    
    if len(user_notes) == 0:
        keyboard = [[InlineKeyboardButton("🏠 Главное меню", callback_data="main_menu")]]
        filter_msg = {
            "favorites": "⭐ У вас нет избранных заметок.",
            "archived": "📦 Архив пуст.",
            "category": f"📁 В категории '{category if category != 'none' else 'Без категории'}' нет заметок."
        }.get(filter_type, "📭 У вас пока нет заметок.")
        await query.edit_message_text(
            filter_msg,
            reply_markup=InlineKeyboardMarkup(keyboard)
        )
        return
    
    per_page = 5
    total_pages = (len(user_notes) + per_page - 1) // per_page
    
    if page >= total_pages:
        page = 0
    
    start_idx = page * per_page
    end_idx = min(start_idx + per_page, len(user_notes))
    page_notes = user_notes[start_idx:end_idx]
    
    message = f"{title} ({len(user_notes)} шт.)\n\n"
    
    for note in page_notes:
        fav_icon = "⭐ " if note.get('favorite', False) else ""
        cat_icon = note.get('category', '')
        message += f"{fav_icon}📌 #{note['id']} - {note['text'][:45]}{'...' if len(note['text']) > 45 else ''}\n"
        if cat_icon:
            message += f"   🏷️ {cat_icon}\n"
        message += f"   📅 {note['date']}\n\n"
    
    # Создаем кнопки для заметок на странице
    keyboard = []
    for note in page_notes:
        fav_icon = "⭐ " if note.get('favorite', False) else ""
        note_text = f"{fav_icon}📌 #{note['id']} - {note['text'][:25]}{'...' if len(note['text']) > 25 else ''}"
        keyboard.append([InlineKeyboardButton(note_text, callback_data=f"note_{note['id']}")])
    
    # Кнопки навигации
    nav_buttons = []
    if total_pages > 1:
        if page > 0:
            nav_buttons.append(InlineKeyboardButton("◀️ Назад", callback_data=f"page_{page-1}_{filter_type}_{category or ''}"))
        if page < total_pages - 1:
            nav_buttons.append(InlineKeyboardButton("Вперед ▶️", callback_data=f"page_{page+1}_{filter_type}_{category or ''}"))
        if nav_buttons:
            keyboard.append(nav_buttons)
    
    keyboard.append([InlineKeyboardButton("🏠 Главное меню", callback_data="main_menu")])
    
    await query.edit_message_text(
        message,
        reply_markup=InlineKeyboardMarkup(keyboard)
    )


async def show_note_detail(query, user_id, note_id):
    """Показывает детали заметки с кнопками действий"""
    notes = load_notes()
    
    if user_id not in notes:
        await query.answer("Заметка не найдена", show_alert=True)
        return
    
    user_notes = notes[user_id]
    note = None
    for n in user_notes:
        if n['id'] == note_id:
            note = n
            break
    
    if not note:
        await query.answer("Заметка не найдена", show_alert=True)
        return
    
    fav_icon = "⭐ " if note.get('favorite', False) else ""
    cat_text = f"\n🏷️ Категория: {note.get('category', 'Без категории')}" if note.get('category') else ""
    arch_text = "\n📦 В архиве" if note.get('archived', False) else ""
    
    message = f"{fav_icon}📌 Заметка #{note['id']}\n\n"
    message += f"📝 {note['text']}\n\n"
    message += f"📅 Создана: {note['date']}{cat_text}{arch_text}"
    
    await query.edit_message_text(
        message,
        reply_markup=get_note_actions_keyboard(note_id, note.get('favorite', False), note.get('archived', False))
    )


async def toggle_favorite(query, user_id, note_id):
    """Переключает статус избранного для заметки"""
    notes = load_notes()
    
    if user_id not in notes:
        await query.answer("Заметка не найдена", show_alert=True)
        return
    
    user_notes = notes[user_id]
    for note in user_notes:
        if note['id'] == note_id:
            note['favorite'] = not note.get('favorite', False)
            save_notes(notes)
            status = "добавлена в" if note['favorite'] else "удалена из"
            await query.answer(f"Заметка {status} избранное")
            await show_note_detail(query, user_id, note_id)
            return
    
    await query.answer("Заметка не найдена", show_alert=True)


async def toggle_archive(query, user_id, note_id):
    """Переключает статус архива для заметки"""
    notes = load_notes()
    
    if user_id not in notes:
        await query.answer("Заметка не найдена", show_alert=True)
        return
    
    user_notes = notes[user_id]
    for note in user_notes:
        if note['id'] == note_id:
            note['archived'] = not note.get('archived', False)
            if note['archived']:
                note['favorite'] = False  # Убираем из избранного при архивации
            save_notes(notes)
            status = "архивирована" if note['archived'] else "восстановлена из архива"
            await query.answer(f"Заметка {status}")
            await show_note_detail(query, user_id, note_id)
            return
    
    await query.answer("Заметка не найдена", show_alert=True)


async def set_note_category(query, user_id, note_id, category):
    """Устанавливает категорию для заметки"""
    notes = load_notes()
    
    if user_id not in notes:
        await query.answer("Заметка не найдена", show_alert=True)
        return
    
    user_notes = notes[user_id]
    for note in user_notes:
        if note['id'] == note_id:
            if category == 'none':
                note.pop('category', None)
                cat_text = "Без категории"
            else:
                note['category'] = category
                cat_text = category
            save_notes(notes)
            if user_id in user_states:
                del user_states[user_id]
            await query.answer(f"Категория установлена: {cat_text}")
            await show_note_detail(query, user_id, note_id)
            return
    
    await query.answer("Заметка не найдена", show_alert=True)


async def delete_note_by_id(query, user_id, note_id):
    """Удаляет заметку по ID"""
    notes = load_notes()
    
    if user_id not in notes:
        await query.answer("Заметка не найдена", show_alert=True)
        return
    
    user_notes = notes[user_id]
    note_found = False
    deleted_text = ""
    
    for i, note in enumerate(user_notes):
        if note['id'] == note_id:
            deleted_text = note['text']
            user_notes.pop(i)
            # Перенумеровываем заметки
            for j, n in enumerate(user_notes, 1):
                n['id'] = j
            note_found = True
            break
    
    if note_found:
        save_notes(notes)
        keyboard = [[InlineKeyboardButton("📋 К списку заметок", callback_data="list_notes")],
                    [InlineKeyboardButton("🏠 Главное меню", callback_data="main_menu")]]
        await query.edit_message_text(
            f"✅ Заметка #{note_id} удалена!\n\n📝 {deleted_text}",
            reply_markup=InlineKeyboardMarkup(keyboard)
        )
    else:
        await query.answer("Заметка не найдена", show_alert=True)


async def show_stats(query, user_id):
    """Показывает статистику заметок"""
    notes = load_notes()
    
    if user_id not in notes or len(notes[user_id]) == 0:
        keyboard = [[InlineKeyboardButton("🏠 Главное меню", callback_data="main_menu")]]
        await query.edit_message_text(
            "📊 Статистика\n\n📭 У вас пока нет заметок.",
            reply_markup=InlineKeyboardMarkup(keyboard)
        )
        return
    
    user_notes = notes[user_id]
    active_notes = [n for n in user_notes if not n.get('archived', False)]
    archived_notes = [n for n in user_notes if n.get('archived', False)]
    favorite_notes = [n for n in user_notes if n.get('favorite', False)]
    
    total_notes = len(user_notes)
    total_active = len(active_notes)
    total_archived = len(archived_notes)
    total_favorites = len(favorite_notes)
    
    # Статистика по категориям
    category_stats = {}
    for note in active_notes:
        cat = note.get('category', 'Без категории')
        category_stats[cat] = category_stats.get(cat, 0) + 1
    
    # Находим самую старую и новую заметку
    if user_notes:
        dates = [datetime.strptime(note['date'], '%Y-%m-%d %H:%M:%S') for note in user_notes]
        oldest = min(dates)
        newest = max(dates)
        avg_length = sum(len(note['text']) for note in user_notes) / total_notes
        
        message = f"📊 Статистика\n\n"
        message += f"📝 Всего заметок: {total_notes}\n"
        message += f"   • Активных: {total_active}\n"
        message += f"   • В архиве: {total_archived}\n"
        message += f"   • Избранных: {total_favorites}\n\n"
        
        if category_stats:
            message += f"📁 По категориям:\n"
            for cat, count in sorted(category_stats.items(), key=lambda x: x[1], reverse=True)[:5]:
                message += f"   • {cat}: {count}\n"
            message += "\n"
        
        message += f"📅 Первая заметка: {oldest.strftime('%Y-%m-%d')}\n"
        message += f"📅 Последняя заметка: {newest.strftime('%Y-%m-%d')}\n"
        message += f"📏 Средняя длина: {int(avg_length)} символов"
    else:
        message = "📊 Статистика\n\n📭 Нет данных"
    
    keyboard = [[InlineKeyboardButton("🏠 Главное меню", callback_data="main_menu")]]
    await query.edit_message_text(
        message,
        reply_markup=InlineKeyboardMarkup(keyboard)
    )


async def export_notes(query, user_id):
    """Экспортирует все заметки в текстовый формат"""
    notes = load_notes()
    
    if user_id not in notes or len(notes[user_id]) == 0:
        await query.answer("Нет заметок для экспорта", show_alert=True)
        return
    
    user_notes = notes[user_id]
    export_text = f"📝 Экспорт заметок\nДата: {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}\n"
    export_text += "=" * 50 + "\n\n"
    
    for note in user_notes:
        fav_icon = "⭐ " if note.get('favorite', False) else ""
        arch_icon = "📦 " if note.get('archived', False) else ""
        cat_text = f" [{note.get('category', 'Без категории')}]" if note.get('category') else ""
        
        export_text += f"{fav_icon}{arch_icon}Заметка #{note['id']}{cat_text}\n"
        export_text += f"Дата: {note['date']}\n"
        export_text += f"Текст: {note['text']}\n"
        export_text += "-" * 50 + "\n\n"
    
    # Отправляем как сообщение (Telegram ограничивает длину, поэтому отправляем частями)
    if len(export_text) > 4000:
        # Разбиваем на части
        parts = [export_text[i:i+4000] for i in range(0, len(export_text), 4000)]
        for part in parts:
            await query.message.reply_text(f"```\n{part}\n```", parse_mode='Markdown')
    else:
        await query.message.reply_text(f"```\n{export_text}\n```", parse_mode='Markdown')
    
    keyboard = [[InlineKeyboardButton("🏠 Главное меню", callback_data="main_menu")]]
    await query.edit_message_text(
        "💾 Экспорт завершен!\n\nВсе заметки отправлены в сообщении выше.",
        reply_markup=InlineKeyboardMarkup(keyboard)
    )


async def new_note(update: Update, context: ContextTypes.DEFAULT_TYPE):
    """Обработчик команды /new"""
    user_id = str(update.effective_user.id)
    notes = load_notes()
    
    if user_id not in notes:
        notes[user_id] = []
    
    if context.args:
        note_text = ' '.join(context.args)
    else:
        user_states[user_id] = "waiting_for_note"
        await update.message.reply_text(
            "📝 Создание новой заметки\n\nОтправьте текст заметки:",
            reply_markup=InlineKeyboardMarkup([[InlineKeyboardButton("❌ Отмена", callback_data="main_menu")]])
        )
        return
    
    note = {
        'id': len(notes[user_id]) + 1,
        'text': note_text,
        'date': datetime.now().strftime('%Y-%m-%d %H:%M:%S'),
        'favorite': False,
        'archived': False
    }
    
    notes[user_id].append(note)
    save_notes(notes)
    
    keyboard = [
        [InlineKeyboardButton("🏷️ Выбрать категорию", callback_data=f"set_cat_{note['id']}")],
        [InlineKeyboardButton("📋 К списку заметок", callback_data="list_notes")],
        [InlineKeyboardButton("🏠 Главное меню", callback_data="main_menu")]
    ]
    await update.message.reply_text(
        f"✅ Заметка #{note['id']} создана!\n\n📝 {note_text}",
        reply_markup=InlineKeyboardMarkup(keyboard)
    )


async def list_notes(update: Update, context: ContextTypes.DEFAULT_TYPE):
    """Обработчик команды /list"""
    user_id = str(update.effective_user.id)
    notes = load_notes()
    
    if user_id not in notes or len(notes[user_id]) == 0:
        keyboard = [[InlineKeyboardButton("🏠 Главное меню", callback_data="main_menu")]]
        await update.message.reply_text(
            "📭 У вас пока нет заметок.\n\nНажмите кнопку ниже, чтобы создать первую заметку!",
            reply_markup=InlineKeyboardMarkup(keyboard)
        )
        return
    
    # Используем callback для показа списка
    query = type('obj', (object,), {
        'edit_message_text': lambda self, text, reply_markup: update.message.reply_text(text, reply_markup=reply_markup),
        'answer': lambda self: None
    })()
    await show_notes_list(query, user_id, page=0, filter_type="all")


async def handle_message(update: Update, context: ContextTypes.DEFAULT_TYPE):
    """Обработчик обычных текстовых сообщений"""
    user_id = str(update.effective_user.id)
    notes = load_notes()
    
    if user_id not in notes:
        notes[user_id] = []
    
    message_text = update.message.text
    
    # Проверяем, является ли сообщение URL
    if is_url(message_text):
        # Проверяем состояние пользователя
        if user_id in user_states:
            state = user_states[user_id]
            
            if state == "waiting_for_image_url":
                if not is_url(message_text):
                    await update.message.reply_text(
                        "❌ Это не ссылка. Пожалуйста, отправьте корректную ссылку на изображение.",
                        reply_markup=InlineKeyboardMarkup([[InlineKeyboardButton("❌ Отмена", callback_data="main_menu")]])
                    )
                    return
                
                del user_states[user_id]
                if is_image_url(message_text) or message_text.lower().endswith(('.jpg', '.jpeg', '.png', '.gif', '.webp', '.bmp')):
                    await update.message.reply_text("⏳ Скачиваю изображение...")
                    success = await download_image_from_url(message_text, update)
                    if not success:
                        await update.message.reply_text(
                            "❌ Не удалось скачать изображение. Проверьте ссылку.",
                            reply_markup=InlineKeyboardMarkup([[InlineKeyboardButton("🏠 Главное меню", callback_data="main_menu")]])
                        )
                    else:
                        await update.message.reply_text(
                            "✅ Изображение скачано!",
                            reply_markup=InlineKeyboardMarkup([[InlineKeyboardButton("🏠 Главное меню", callback_data="main_menu")]])
                        )
                else:
                    await update.message.reply_text(
                        "❌ Неподдерживаемая ссылка. Отправьте ссылку на изображение из Instagram, Twitter, VK, Telegram, Pinterest, Reddit, Imgur или прямую ссылку на изображение.",
                        reply_markup=InlineKeyboardMarkup([[InlineKeyboardButton("🏠 Главное меню", callback_data="main_menu")]])
                    )
                return
            
            elif state == "waiting_for_music_url":
                if not is_url(message_text):
                    await update.message.reply_text(
                        "❌ Это не ссылка. Пожалуйста, отправьте корректную ссылку на трек из SoundCloud.",
                        reply_markup=InlineKeyboardMarkup([[InlineKeyboardButton("❌ Отмена", callback_data="main_menu")]])
                    )
                    return
                
                del user_states[user_id]
                if is_soundcloud_url(message_text):
                    success = await download_music_from_soundcloud(message_text, update)
                    if success:
                        keyboard = [[InlineKeyboardButton("🏠 Главное меню", callback_data="main_menu")]]
                        await update.message.reply_text(
                            "✅ Готово!",
                            reply_markup=InlineKeyboardMarkup(keyboard)
                        )
                else:
                    await update.message.reply_text(
                        "❌ Это не ссылка на SoundCloud. Отправьте корректную ссылку на трек из SoundCloud.",
                        reply_markup=InlineKeyboardMarkup([[InlineKeyboardButton("🏠 Главное меню", callback_data="main_menu")]])
                    )
                return
        
        # Если URL без состояния, пытаемся определить тип
        if is_image_url(message_text) or message_text.lower().endswith(('.jpg', '.jpeg', '.png', '.gif', '.webp', '.bmp')):
            await update.message.reply_text("⏳ Скачиваю изображение...")
            success = await download_image_from_url(message_text, update)
            if success:
                await update.message.reply_text(
                    "✅ Изображение скачано!",
                    reply_markup=InlineKeyboardMarkup([[InlineKeyboardButton("🏠 Главное меню", callback_data="main_menu")]])
                )
            else:
                await update.message.reply_text(
                    "❌ Не удалось скачать изображение. Используйте кнопку '🖼️ Скачать изображение' для помощи.",
                    reply_markup=InlineKeyboardMarkup([[InlineKeyboardButton("🏠 Главное меню", callback_data="main_menu")]])
                )
            return
        
        if is_soundcloud_url(message_text):
            success = await download_music_from_soundcloud(message_text, update)
            if success:
                keyboard = [[InlineKeyboardButton("🏠 Главное меню", callback_data="main_menu")]]
                await update.message.reply_text(
                    "✅ Готово!",
                    reply_markup=InlineKeyboardMarkup(keyboard)
                )
            return
    
    # Проверяем состояние пользователя
    if user_id in user_states:
        state = user_states[user_id]
        
        if state == "waiting_for_note":
            note_text = update.message.text
            note = {
                'id': len(notes[user_id]) + 1,
                'text': note_text,
                'date': datetime.now().strftime('%Y-%m-%d %H:%M:%S'),
                'favorite': False,
                'archived': False
            }
            notes[user_id].append(note)
            save_notes(notes)
            del user_states[user_id]
            
            keyboard = [
                [InlineKeyboardButton("🏷️ Выбрать категорию", callback_data=f"set_cat_{note['id']}")],
                [InlineKeyboardButton("📋 К списку заметок", callback_data="list_notes")],
                [InlineKeyboardButton("🏠 Главное меню", callback_data="main_menu")]
            ]
            await update.message.reply_text(
                f"✅ Заметка #{note['id']} создана!\n\n📝 {note_text}",
                reply_markup=InlineKeyboardMarkup(keyboard)
            )
            return
        
        elif state == "waiting_for_search":
            search_term = update.message.text.lower()
            user_notes = [n for n in notes.get(user_id, []) if not n.get('archived', False)]
            found_notes = [n for n in user_notes if search_term in n['text'].lower()]
            del user_states[user_id]
            
            if not found_notes:
                keyboard = [[InlineKeyboardButton("🏠 Главное меню", callback_data="main_menu")]]
                await update.message.reply_text(
                    f"🔍 По запросу '{update.message.text}' ничего не найдено.",
                    reply_markup=InlineKeyboardMarkup(keyboard)
                )
                return
            
            message = f"🔍 Найдено заметок: {len(found_notes)}\n\n"
            keyboard = []
            for note in found_notes[:10]:  # Показываем максимум 10
                fav_icon = "⭐ " if note.get('favorite', False) else ""
                message += f"{fav_icon}📌 #{note['id']} - {note['text'][:50]}{'...' if len(note['text']) > 50 else ''}\n"
                message += f"   📅 {note['date']}\n\n"
                keyboard.append([InlineKeyboardButton(
                    f"{fav_icon}📌 #{note['id']} - {note['text'][:30]}{'...' if len(note['text']) > 30 else ''}",
                    callback_data=f"note_{note['id']}"
                )])
            
            keyboard.append([InlineKeyboardButton("🏠 Главное меню", callback_data="main_menu")])
            await update.message.reply_text(
                message,
                reply_markup=InlineKeyboardMarkup(keyboard)
            )
            return
        
        elif state.startswith("editing_"):
            note_id = int(state.split("_")[1])
            user_notes = notes.get(user_id, [])
            
            for note in user_notes:
                if note['id'] == note_id:
                    old_text = note['text']
                    note['text'] = update.message.text
                    note['date'] = datetime.now().strftime('%Y-%m-%d %H:%M:%S')
                    save_notes(notes)
                    del user_states[user_id]
                    
                    keyboard = [
                        [InlineKeyboardButton("📋 К списку заметок", callback_data="list_notes")],
                        [InlineKeyboardButton("🏠 Главное меню", callback_data="main_menu")]
                    ]
                    await update.message.reply_text(
                        f"✅ Заметка #{note_id} отредактирована!\n\n"
                        f"📝 Было: {old_text}\n"
                        f"📝 Стало: {note['text']}",
                        reply_markup=InlineKeyboardMarkup(keyboard)
                    )
                    return
    
    # Если нет состояния, создаем заметку по умолчанию
    note_text = update.message.text
    note = {
        'id': len(notes[user_id]) + 1,
        'text': note_text,
        'date': datetime.now().strftime('%Y-%m-%d %H:%M:%S'),
        'favorite': False,
        'archived': False
    }
    
    notes[user_id].append(note)
    save_notes(notes)
    
    keyboard = [
        [InlineKeyboardButton("🏷️ Выбрать категорию", callback_data=f"set_cat_{note['id']}")],
        [InlineKeyboardButton("📋 К списку заметок", callback_data="list_notes")],
        [InlineKeyboardButton("🏠 Главное меню", callback_data="main_menu")]
    ]
    await update.message.reply_text(
        f"✅ Заметка #{note['id']} создана!\n\n📝 {note_text}",
        reply_markup=InlineKeyboardMarkup(keyboard)
    )


def main():
    """Основная функция запуска бота"""
    if BOT_TOKEN == 'YOUR_BOT_TOKEN_HERE':
        print("❌ Ошибка: Установите BOT_TOKEN в переменную окружения или в файле bot.py")
        print("Получите токен у @BotFather в Telegram")
        return
    
    # Создаем приложение
    application = Application.builder().token(BOT_TOKEN).build()
    
    # Регистрируем обработчики
    application.add_handler(CommandHandler("start", start))
    application.add_handler(CommandHandler("help", help_command))
    application.add_handler(CommandHandler("new", new_note))
    application.add_handler(CommandHandler("list", list_notes))
    application.add_handler(CallbackQueryHandler(button_callback))
    application.add_handler(MessageHandler(filters.TEXT & ~filters.COMMAND, handle_message))
    
    # Запускаем бота
    print("🤖 Бот запущен...")
    application.run_polling(allowed_updates=Update.ALL_TYPES)


if __name__ == '__main__':
    main()
