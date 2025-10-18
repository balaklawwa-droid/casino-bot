import json
import os
import random
import time
import requests
import threading
from datetime import datetime
from dotenv import load_dotenv

# Загружаем переменные окружения
load_dotenv()

# Конфигурация
BOT_TOKEN = os.getenv('BOT_TOKEN')
if not BOT_TOKEN:
    raise ValueError("BOT_TOKEN не найден в переменных окружения")

# URL вашего GitHub Pages (замените на ваш)
GITHUB_PAGES_URL = "https://your-username.github.io/casino-bot"

# Настройки рулетки
ROULETTE_PRIZES = {
    "1_star": {"name": "1 звезда", "probability": 40, "stars": 1},
    "3_stars": {"name": "3 звезды", "probability": 25, "stars": 3},
    "5_stars": {"name": "5 звезд", "probability": 15, "stars": 5},
    "10_stars": {"name": "10 звезд", "probability": 10, "stars": 10},
    "20_stars": {"name": "20 звезд", "probability": 7, "stars": 20},
    "50_stars": {"name": "50 звезд", "probability": 2.5, "stars": 50},
    "jackpot": {"name": "ДЖЕКПОТ! 100 звезд", "probability": 0.5, "stars": 100}
}

# Настройки подарков за звезды
GIFTS_FOR_STARS = {
    1: "🎁 Обычный подарок",
    3: "🎁 Хороший подарок", 
    5: "🎁 Отличный подарок",
    10: "🎁 Премиум подарок",
    20: "🎁 Редкий подарок",
    50: "🎁 Эпический подарок",
    100: "🎁 Легендарный подарок"
}

class SimpleDatabase:
    def __init__(self, filename: str = "users_data.json"):
        self.filename = filename
        self.data = self.load_data()
    
    def load_data(self):
        if os.path.exists(self.filename):
            try:
                with open(self.filename, 'r', encoding='utf-8') as f:
                    return json.load(f)
            except (json.JSONDecodeError, FileNotFoundError):
                return {}
        return {}
    
    def save_data(self):
        with open(self.filename, 'w', encoding='utf-8') as f:
            json.dump(self.data, f, ensure_ascii=False, indent=2)
    
    def get_user_data(self, user_id: int):
        user_id_str = str(user_id)
        if user_id_str not in self.data:
            self.data[user_id_str] = {
                "stars": 0,
                "total_spins": 0,
                "total_winnings": 0,
                "gifts_received": []
            }
        return self.data[user_id_str]
    
    def update_user_stars(self, user_id: int, stars: int):
        user_data = self.get_user_data(user_id)
        user_data["stars"] += stars
        if stars > 0:
            user_data["total_winnings"] += stars
        self.save_data()
    
    def spend_user_stars(self, user_id: int, stars: int) -> bool:
        user_data = self.get_user_data(user_id)
        if user_data["stars"] >= stars:
            user_data["stars"] -= stars
            self.save_data()
            return True
        return False
    
    def add_spin(self, user_id: int):
        user_data = self.get_user_data(user_id)
        user_data["total_spins"] += 1
        self.save_data()
    
    def add_gift(self, user_id: int, gift: str):
        user_data = self.get_user_data(user_id)
        user_data["gifts_received"].append(gift)
        self.save_data()

class SimpleRoulette:
    def __init__(self):
        self.prizes = ROULETTE_PRIZES
    
    def spin(self):
        weighted_prizes = []
        for prize_key, prize_data in self.prizes.items():
            for _ in range(int(prize_data["probability"] * 10)):
                weighted_prizes.append((prize_key, prize_data))
        
        selected_prize = random.choice(weighted_prizes)
        return selected_prize
    
    def get_prize_emoji(self, stars: int) -> str:
        if stars == 1:
            return "⭐"
        elif stars == 3:
            return "⭐⭐⭐"
        elif stars == 5:
            return "⭐⭐⭐⭐⭐"
        elif stars == 10:
            return "⭐⭐⭐⭐⭐⭐⭐⭐⭐⭐"
        elif stars == 20:
            return "⭐⭐⭐⭐⭐⭐⭐⭐⭐⭐⭐⭐⭐⭐⭐⭐⭐⭐"
        elif stars == 50:
            return "⭐⭐⭐⭐⭐⭐⭐⭐⭐⭐⭐⭐⭐⭐⭐⭐⭐⭐⭐⭐⭐⭐⭐⭐⭐⭐⭐⭐⭐⭐⭐⭐⭐⭐"
        elif stars == 100:
            return "🎰"
        else:
            return "⭐" * min(stars, 20)
    
    def format_prize_message(self, prize_key: str, prize_data):
        stars = prize_data["stars"]
        emoji = self.get_prize_emoji(stars)
        
        if prize_key == "jackpot":
            return f"🎰🎉 ДЖЕКПОТ! 🎉🎰\n\n{emoji} {prize_data['name']}!"
        else:
            return f"🎉 Вы выиграли!\n\n{emoji} {prize_data['name']}!"

class SimpleGiftSystem:
    def __init__(self):
        self.gifts = GIFTS_FOR_STARS
    
    def get_available_gifts(self, user_stars: int):
        available = []
        for stars_required, gift_name in self.gifts.items():
            if user_stars >= stars_required:
                available.append({
                    "stars_required": stars_required,
                    "gift_name": gift_name,
                    "can_afford": True
                })
            else:
                available.append({
                    "stars_required": stars_required,
                    "gift_name": gift_name,
                    "can_afford": False
                })
        return available
    
    def get_gift_for_stars(self, stars: int):
        return self.gifts.get(stars)
    
    def format_gifts_list(self, user_stars: int) -> str:
        available_gifts = self.get_available_gifts(user_stars)
        
        message = "🎁 Доступные подарки:\n\n"
        
        for gift in available_gifts:
            status = "✅" if gift["can_afford"] else "❌"
            stars_emoji = "⭐" * min(gift["stars_required"], 10)
            message += f"{status} {gift['gift_name']} - {stars_emoji} {gift['stars_required']} звезд\n"
        
        message += f"\n💰 Ваш баланс: {user_stars} звезд"
        return message

class TelegramBot:
    def __init__(self, token):
        self.token = token
        self.base_url = f"https://api.telegram.org/bot{token}"
        self.db = SimpleDatabase()
        self.roulette = SimpleRoulette()
        self.gift_system = SimpleGiftSystem()
        self.last_update_id = 0
        
        # Настройка веб-приложения
        self.setup_webapp()
    
    def setup_webapp(self):
        """Настройка кнопки меню для мини-приложения"""
        url = f"{self.base_url}/setMenuButton"
        data = {
            "menu_button": {
                "type": "web_app",
                "text": "🎰 Mini App",
                "web_app": {
                    "url": GITHUB_PAGES_URL
                }
            }
        }
        try:
            response = requests.post(url, json=data)
            print(f"Menu button setup: {response.json()}")
        except Exception as e:
            print(f"Error setting up menu button: {e}")
    
    def send_message(self, chat_id, text, reply_markup=None):
        url = f"{self.base_url}/sendMessage"
        data = {
            "chat_id": chat_id,
            "text": text,
            "parse_mode": "HTML"
        }
        if reply_markup:
            data["reply_markup"] = reply_markup
        
        response = requests.post(url, json=data)
        return response.json()
    
    def edit_message(self, chat_id, message_id, text, reply_markup=None):
        url = f"{self.base_url}/editMessageText"
        data = {
            "chat_id": chat_id,
            "message_id": message_id,
            "text": text,
            "parse_mode": "HTML"
        }
        if reply_markup:
            data["reply_markup"] = reply_markup
        
        response = requests.post(url, json=data)
        return response.json()
    
    def answer_callback_query(self, callback_query_id, text=None):
        url = f"{self.base_url}/answerCallbackQuery"
        data = {
            "callback_query_id": callback_query_id
        }
        if text:
            data["text"] = text
        
        response = requests.post(url, json=data)
        return response.json()
    
    def get_updates(self):
        url = f"{self.base_url}/getUpdates"
        params = {
            "offset": self.last_update_id + 1,
            "timeout": 30
        }
        response = requests.get(url, params=params)
        return response.json()
    
    def handle_start(self, chat_id, user_id):
        self.db.get_user_data(user_id)
        message = ("🎰 Добро пожаловать в казино-рулетку!\n\n"
                   "Крутите рулетку и выигрывайте звезды!\n"
                   "Звезды можно обменять на подарки!\n\n"
                   "Команды:\n"
                   "/spin - Крутить рулетку\n"
                   "/balance - Мой баланс\n"
                   "/gifts - Обменять звезды на подарки\n"
                   "/help - Помощь\n\n"
                   f"🌐 Mini App: {GITHUB_PAGES_URL}")
        self.send_message(chat_id, message)
    
    def handle_help(self, chat_id):
        message = ("🎰 Помощь по боту-рулетке\n\n"
                  "Команды:\n"
                  "/spin - Крутить рулетку (бесплатно)\n"
                  "/balance - Посмотреть баланс звезд\n"
                  "/gifts - Обменять звезды на подарки\n"
                  "/help - Показать это сообщение\n\n"
                  "Призы:\n"
                  "⭐ 1 звезда (40%)\n"
                  "⭐⭐⭐ 3 звезды (25%)\n"
                  "⭐⭐⭐⭐⭐ 5 звезд (15%)\n"
                  "⭐⭐⭐⭐⭐⭐⭐⭐⭐⭐ 10 звезд (10%)\n"
                  "⭐⭐⭐⭐⭐⭐⭐⭐⭐⭐⭐⭐⭐⭐⭐⭐⭐⭐ 20 звезд (7%)\n"
                  "⭐⭐⭐⭐⭐⭐⭐⭐⭐⭐⭐⭐⭐⭐⭐⭐⭐⭐⭐⭐⭐⭐⭐⭐⭐⭐⭐⭐⭐⭐⭐⭐⭐⭐ 50 звезд (2.5%)\n"
                  "🎰 ДЖЕКПОТ! 100 звезд (0.5%)")
        self.send_message(chat_id, message)
    
    def handle_balance(self, chat_id, user_id):
        user_data = self.db.get_user_data(user_id)
        stars = user_data["stars"]
        message = f"💰 Ваш баланс: {stars} звезд"
        self.send_message(chat_id, message)
    
    def handle_spin(self, chat_id, user_id):
        # Отправляем сообщение о кручении
        spinning_msg = self.send_message(chat_id, "🎰 Крутим рулетку...")
        message_id = spinning_msg["result"]["message_id"]
        
        # Ждем 2 секунды
        time.sleep(2)
        
        # Крутим рулетку
        prize_key, prize_data = self.roulette.spin()
        stars_won = prize_data["stars"]
        
        # Обновляем данные пользователя
        self.db.update_user_stars(user_id, stars_won)
        self.db.add_spin(user_id)
        
        # Формируем сообщение о выигрыше
        prize_message = self.roulette.format_prize_message(prize_key, prize_data)
        
        # Обновляем сообщение
        self.edit_message(chat_id, message_id, prize_message)
    
    def handle_gifts(self, chat_id, user_id):
        user_data = self.db.get_user_data(user_id)
        user_stars = user_data["stars"]
        
        if user_stars == 0:
            self.send_message(chat_id, "❌ У вас недостаточно звезд для обмена на подарки!")
            return
        
        # Создаем клавиатуру с подарками
        keyboard = []
        available_gifts = self.gift_system.get_available_gifts(user_stars)
        
        for gift in available_gifts:
            if gift["can_afford"]:
                button_text = f"🎁 {gift['gift_name']} - {gift['stars_required']}⭐"
                callback_data = f"gift_{gift['stars_required']}"
                keyboard.append([{"text": button_text, "callback_data": callback_data}])
        
        if not keyboard:
            self.send_message(chat_id, "❌ У вас недостаточно звезд для обмена на подарки!")
            return
        
        keyboard.append([{"text": "❌ Отмена", "callback_data": "cancel"}])
        
        reply_markup = {"inline_keyboard": keyboard}
        gifts_list = self.gift_system.format_gifts_list(user_stars)
        self.send_message(chat_id, gifts_list, reply_markup)
    
    def handle_callback(self, chat_id, message_id, callback_data, user_id):
        if callback_data == "cancel":
            self.edit_message(chat_id, message_id, "❌ Обмен отменен")
            return
        
        if callback_data.startswith("gift_"):
            stars_required = int(callback_data.split("_")[1])
            user_data = self.db.get_user_data(user_id)
            
            if user_data["stars"] >= stars_required:
                # Тратим звезды
                self.db.spend_user_stars(user_id, stars_required)
                
                # Получаем подарок
                gift = self.gift_system.get_gift_for_stars(stars_required)
                self.db.add_gift(user_id, gift)
                
                # Отправляем сообщение о получении подарка
                self.edit_message(chat_id, message_id, f"🎉 Поздравляем! Вы получили: {gift}")
            else:
                self.edit_message(chat_id, message_id, "❌ Недостаточно звезд!")
    
    def process_update(self, update):
        if "message" in update:
            message = update["message"]
            chat_id = message["chat"]["id"]
            user_id = message["from"]["id"]
            text = message.get("text", "")
            
            if text == "/start":
                self.handle_start(chat_id, user_id)
            elif text == "/help":
                self.handle_help(chat_id)
            elif text == "/balance":
                self.handle_balance(chat_id, user_id)
            elif text == "/spin":
                self.handle_spin(chat_id, user_id)
            elif text == "/gifts":
                self.handle_gifts(chat_id, user_id)
        
        elif "callback_query" in update:
            callback_query = update["callback_query"]
            chat_id = callback_query["message"]["chat"]["id"]
            message_id = callback_query["message"]["message_id"]
            user_id = callback_query["from"]["id"]
            callback_data = callback_query["data"]
            
            self.answer_callback_query(callback_query["id"])
            self.handle_callback(chat_id, message_id, callback_data, user_id)
    
    def run(self):
        print("Bot started! Press Ctrl+C to stop.")
        print(f"Mini App URL: {GITHUB_PAGES_URL}")
        try:
            while True:
                updates = self.get_updates()
                if updates["ok"]:
                    for update in updates["result"]:
                        self.last_update_id = update["update_id"]
                        self.process_update(update)
                time.sleep(1)
        except KeyboardInterrupt:
            print("\nBot stopped.")

if __name__ == "__main__":
    bot = TelegramBot(BOT_TOKEN)
    bot.run()
