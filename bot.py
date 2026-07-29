import telebot, json, os, threading, random, datetime, sys
from flask import Flask
from telebot import types

TOKEN = "8833519988:AAGoS8H4zWEpKQVoMuZeCqMNX5JWm9Hhvso"
ADMIN_ID = 7844240869
FRIEND_ID = 5704168653
bot = telebot.TeleBot(TOKEN)
app = Flask(__name__)

DB_FILE = "players.json"
CLUBS_FILE = "clubs.json"
PROMO_FILE = "promo.json"
DAILY_FILE = "daily.json"
SEASON_FILE = "season.json"
QUIZ_FILE = "quiz.json"
WHEEL_FILE = "wheel.json"
SHOP_OFFERS_FILE = "shop_offers.json"
VIP_FILE = "vip.json"
EVENT_FILE = "event.json"
SETTINGS_FILE = "settings.json"
SNEAK_FILE = "sneak.json"

db = {}
clubs = {}
promo_codes = {"BRAWL2026": 100, "AFTONBOY": 100, "HEROES": "heroes"}
daily_tasks = {}
season_data = {}
quiz_data = {}
wheel_data = {}
shop_offers = {}
vip_data = {}
event_data = {}
settings = {"greeting": "👋 Привет, {name}!", "news": []}
sneak_data = {}
start_time = datetime.datetime.now()
duel_requests = {}

ALLOWED_USERS = [ADMIN_ID, FRIEND_ID]

ALL_BRAWLERS = [
    "Шелли", "Кольт", "Булл", "Брок", "Эль Примо", "Барли", "Поко", "Роза",
    "Рико", "Дэррил", "Пенни", "Карл", "Джеки", "Гас", "Мэнди", "Мейси",
    "Хэнк", "Пирс", "Сэм", "Белл", "Базз", "Гриф", "Сэнди", "Леон",
    "Кроу", "Спайк", "Мег", "Сёрдж", "Колетт", "Эдгар", "Байрон", "Стью",
    "Фэнг", "Ворон", "Мэйси", "Драко", "Мелоди", "Луми", "Дамиан", "Сириус",
    "Кенджи", "Кадзэ", "Нори", "Джэ Ён", "Грифф", "Мортис", "Тара"
]

BRAWLER_RANKS = [
    {"name": "Новичок", "min_wins": 0, "emoji": "🌱"},
    {"name": "Боец", "min_wins": 10, "emoji": "⚔️"},
    {"name": "Ветеран", "min_wins": 50, "emoji": "🎖️"},
    {"name": "Мастер", "min_wins": 100, "emoji": "🏅"},
    {"name": "Элитный", "min_wins": 200, "emoji": "💎"},
    {"name": "Легенда", "min_wins": 500, "emoji": "🌟"},
    {"name": "Бессмертный", "min_wins": 1000, "emoji": "👑"},
]

ALL_TITLES = [
    {"name": "🥊 Боец", "condition": "total_wins >= 10"},
    {"name": "🔥 Горячий", "condition": "total_wins >= 50"},
    {"name": "💎 Бриллиантовый", "condition": "total_wins >= 500"},
    {"name": "👑 Король", "condition": "trophies >= 10000"},
    {"name": "⚔️ Воин", "condition": "duel_wins >= 50"},
    {"name": "🌟 Звёздный", "condition": "total_wins >= 1000"},
    {"name": "🏆 Чемпион", "condition": "tournament_wins >= 1"},
    {"name": "💠 Мифический", "condition": "len(brawlers) >= 20"},
    {"name": "👾 Легендарный", "condition": "len(brawlers) >= len(ALL_BRAWLERS)"},
    {"name": "💫 Бессмертный", "condition": "trophies >= 50000"},
]

ALL_SKINS = [
    {"name": "Кольт - Шериф", "price": 300, "emoji": "🤠", "brawler": "Кольт"},
    {"name": "Булл - Викинг", "price": 350, "emoji": "🐂", "brawler": "Булл"},
    {"name": "Леон - Тень", "price": 500, "emoji": "🦎", "brawler": "Леон"},
    {"name": "Спайк - Сакура", "price": 700, "emoji": "🌵", "brawler": "Спайк"},
    {"name": "Кроу - Якудза", "price": 800, "emoji": "🐦", "brawler": "Кроу"},
    {"name": "Эль Примо - Рестлер", "price": 400, "emoji": "💪", "brawler": "Эль Примо"},
    {"name": "Фэнг - Ниндзя", "price": 600, "emoji": "🥷", "brawler": "Фэнг"},
    {"name": "Ворон - Тень", "price": 650, "emoji": "🐦‍⬛", "brawler": "Ворон"},
    {"name": "Мортис - Граф", "price": 700, "emoji": "🧛", "brawler": "Мортис"},
]

ALL_BOXES = [
    {"name": "Обычный ящик", "key": "обычный", "emoji": "📦", "chance": 0.1, "coins": (20, 50), "tokens": (10, 30)},
    {"name": "Большой ящик", "key": "большой", "emoji": "📦", "chance": 0.25, "coins": (50, 100), "tokens": (20, 50)},
    {"name": "Мега ящик", "key": "мега", "emoji": "🎁", "chance": 0.5, "coins": (80, 150), "tokens": (30, 80)},
    {"name": "Легендарный ящик", "key": "легендарный", "emoji": "🌟", "chance": 0.8, "coins": (100, 300), "tokens": (50, 100)},
    {"name": "Омега ящик", "key": "омега", "emoji": "⚡", "chance": 1.0, "coins": (500, 1000), "tokens": (100, 200)},
    {"name": "Ящик Баффи", "key": "баффи", "emoji": "💫", "chance": 0.0, "coins": (0, 0), "tokens": (0, 0)},
]

SHOP_LEVELS = {
    1: {"discount": 0, "xp_needed": 0},
    2: {"discount": 2, "xp_needed": 100},
    3: {"discount": 4, "xp_needed": 250},
    4: {"discount": 6, "xp_needed": 500},
    5: {"discount": 8, "xp_needed": 800},
    6: {"discount": 10, "xp_needed": 1200},
    7: {"discount": 12, "xp_needed": 1700},
    8: {"discount": 15, "xp_needed": 2300},
    9: {"discount": 18, "xp_needed": 3000},
    10: {"discount": 20, "xp_needed": 4000},
}

RANKS = [
    {"name": "Бронза", "min_trophies": 0, "emoji": "🥉"},
    {"name": "Серебро", "min_trophies": 500, "emoji": "🥈"},
    {"name": "Золото", "min_trophies": 1000, "emoji": "🥇"},
    {"name": "Платина", "min_trophies": 2000, "emoji": "💎"},
    {"name": "Алмаз", "min_trophies": 3500, "emoji": "💠"},
    {"name": "Легенда", "min_trophies": 5000, "emoji": "🌟"},
    {"name": "Мастер", "min_trophies": 7500, "emoji": "👑"},
]

PLAYER_STATUSES = [
    {"name": "Новичок", "min_trophies": 0, "emoji": "🌱"},
    {"name": "Боец", "min_trophies": 100, "emoji": "⚔️"},
    {"name": "Ветеран", "min_trophies": 500, "emoji": "🎖️"},
    {"name": "Мастер", "min_trophies": 1000, "emoji": "🏅"},
    {"name": "Легенда", "min_trophies": 2500, "emoji": "🌟"},
    {"name": "Чемпион", "min_trophies": 5000, "emoji": "👑"},
    {"name": "Бессмертный", "min_trophies": 10000, "emoji": "🔥"},
]

CLUB_LEVELS = {
    1: {"name": "Новичок", "xp_needed": 0, "bonus": 0, "emoji": "🌱"},
    2: {"name": "Боевой", "xp_needed": 1000, "bonus": 5, "emoji": "⚔️"},
    3: {"name": "Сильный", "xp_needed": 3000, "bonus": 10, "emoji": "💪"},
    4: {"name": "Элитный", "xp_needed": 6000, "bonus": 15, "emoji": "🏅"},
    5: {"name": "Мастерский", "xp_needed": 10000, "bonus": 20, "emoji": "🎖️"},
    6: {"name": "Легендарный", "xp_needed": 15000, "bonus": 25, "emoji": "🌟"},
    7: {"name": "Мифический", "xp_needed": 25000, "bonus": 30, "emoji": "💠"},
    8: {"name": "Божественный", "xp_needed": 40000, "bonus": 40, "emoji": "👑"},
    9: {"name": "Абсолютный", "xp_needed": 60000, "bonus": 50, "emoji": "🔥"},
    10: {"name": "Бессмертный", "xp_needed": 100000, "bonus": 75, "emoji": "💫"},
}

BP_FREE_REWARDS = {
    5: {"type": "box", "name": "Обычный ящик", "key": "обычный"},
    10: {"type": "gems", "amount": 5},
    15: {"type": "coins", "amount": 50},
    20: {"type": "power", "amount": 20},
    25: {"type": "box", "name": "Мега ящик", "key": "мега"},
    30: {"type": "gems", "amount": 10},
    35: {"type": "coins", "amount": 100},
    40: {"type": "power", "amount": 30},
    45: {"type": "box", "name": "Большой ящик", "key": "большой"},
    50: {"type": "box", "name": "Легендарный ящик", "key": "легендарный"},
    55: {"type": "gems", "amount": 15},
    60: {"type": "coins", "amount": 150},
    65: {"type": "power", "amount": 50},
    70: {"type": "box", "name": "Легендарный ящик", "key": "легендарный"},
}

BP_PREMIUM_REWARDS_BASE = {
    5: {"type": "box", "name": "Обычный ящик", "key": "обычный"},
    10: {"type": "gems", "amount": 10},
    15: {"type": "coins", "amount": 100},
    20: {"type": "power", "amount": 40},
    25: {"type": "box", "name": "Мега ящик", "key": "мега"},
    30: {"type": "brawler", "name": "Бастер"},
    35: {"type": "gems", "amount": 15},
    40: {"type": "coins", "amount": 200},
    45: {"type": "power", "amount": 60},
    50: {"type": "box", "name": "Легендарный ящик", "key": "легендарный"},
    55: {"type": "gems", "amount": 20},
    60: {"type": "coins", "amount": 250},
    65: {"type": "power", "amount": 80},
    70: {"type": "brawler", "name": "Бастер с бензопилой"},
}

BP_PREMIUM_EXTRA = {
    5: {"type": "gems", "amount": 3},
    10: {"type": "coins", "amount": 50},
    15: {"type": "power", "amount": 15},
    20: {"type": "gems", "amount": 5},
    25: {"type": "coins", "amount": 100},
    30: {"type": "power", "amount": 25},
    35: {"type": "gems", "amount": 5},
    40: {"type": "coins", "amount": 150},
    45: {"type": "power", "amount": 35},
    50: {"type": "gems", "amount": 10},
    55: {"type": "coins", "amount": 200},
    60: {"type": "power", "amount": 45},
    65: {"type": "gems", "amount": 10},
    70: {"type": "coins", "amount": 300},
}

def get_season_brawlers():
    today = datetime.datetime.now()
    season_start = datetime.datetime(2026, 8, 17)
    if today >= season_start:
        return {30: {"type": "brawler", "name": "Джанет"}, 70: {"type": "brawler", "name": "Валькирия Джанет"}}
    else:
        return {30: {"type": "brawler", "name": "Бастер"}, 70: {"type": "brawler", "name": "Бастер с бензопилой"}}

season_brawlers = get_season_brawlers()
BP_PREMIUM_REWARDS = BP_PREMIUM_REWARDS_BASE.copy()
BP_PREMIUM_REWARDS[30] = season_brawlers[30]
BP_PREMIUM_REWARDS[70] = season_brawlers[70]

ROAD_REWARDS = {
    100: {"type": "coins", "amount": 50},
    200: {"type": "coins", "amount": 100},
    300: {"type": "gems", "amount": 5},
    400: {"type": "coins", "amount": 150},
    500: {"type": "brawler", "name": "Кольт"},
    600: {"type": "coins", "amount": 200},
    700: {"type": "gems", "amount": 10},
    800: {"type": "coins", "amount": 250},
    900: {"type": "coins", "amount": 300},
    1000: {"type": "gems", "amount": 15},
    1500: {"type": "coins", "amount": 500},
    2000: {"type": "brawler", "name": "Леон"},
    2500: {"type": "gems", "amount": 20},
    3000: {"type": "coins", "amount": 700},
    3500: {"type": "gems", "amount": 25},
    4000: {"type": "coins", "amount": 800},
    4500: {"type": "brawler", "name": "Кроу"},
    5000: {"type": "gems", "amount": 30},
    6000: {"type": "coins", "amount": 1000},
    7000: {"type": "brawler", "name": "Спайк"},
    8000: {"type": "gems", "amount": 35},
    9000: {"type": "coins", "amount": 1200},
    10000: {"type": "brawler", "name": "Мег"},
    12000: {"type": "gems", "amount": 40},
    15000: {"type": "coins", "amount": 1500},
    20000: {"type": "brawler", "name": "Сёрдж"},
    25000: {"type": "gems", "amount": 50},
    30000: {"type": "coins", "amount": 2000},
    40000: {"type": "brawler", "name": "Колетт"},
    50000: {"type": "gems", "amount": 75},
    75000: {"type": "coins", "amount": 3000},
    100000: {"type": "brawler", "name": "Эдгар"},
    150000: {"type": "gems", "amount": 100},
    200000: {"type": "coins", "amount": 5000},
    300000: {"type": "brawler", "name": "Байрон"},
    400000: {"type": "gems", "amount": 150},
    500000: {"type": "brawler", "name": "Стью"},
}

IMAGES = {
    "lobby": "AgACAgIAAxkBAAIIA2popOYYlFRz4SBvt2falgOjFUiLAAK7HGsbRNtJS2hfv66tVZ13AQADAgADdwADPQQ",
    "bp": "AgACAgIAAxkBAAIICWpophFjkPZ2djgfInZlWfztSDC1AALAHGsbRNtJSzjqI7PmRE-fAQADAgADeQADPQQ",
    "shop": "AgACAgIAAxkBAAIIDWpophklBt0kg_hdckJuPVDFA4WQAALBHGsbRNtJS0MNwof56NQqAQADAgADeQADPQQ"
}

ACHIEVEMENTS = {
    "first_win": {"name": "🏆 Первая победа", "desc": "Одержать первую победу", "reward": 50},
    "brawler_collector": {"name": "🌟 Коллекционер", "desc": "Собрать 5 бойцов", "reward": 100},
    "rich": {"name": "💰 Богач", "desc": "Накопить 5000 монет", "reward": 200},
    "club_creator": {"name": "👑 Создатель клуба", "desc": "Создать свой клуб", "reward": 150},
    "club_member": {"name": "🤝 В клубе", "desc": "Вступить в клуб", "reward": 50},
    "bp_master": {"name": "🎟️ Мастер БП", "desc": "Достичь 25 уровня Brawl Pass", "reward": 300},
    "box_opener": {"name": "🎁 Открыватель", "desc": "Открыть 10 ящиков", "reward": 150},
    "winner": {"name": "🏅 Победитель", "desc": "Одержать 50 побед", "reward": 200},
    "brawler_master": {"name": "👑 Мастер бойцов", "desc": "Собрать всех бойцов", "reward": 500},
    "legendary": {"name": "🌟 Легендарный", "desc": "Достичь 5000 кубков", "reward": 300},
    "bp_70": {"name": "💎 Мастер БП 2.0", "desc": "Достичь 70 уровня Brawl Pass", "reward": 500},
    "win_streak_5": {"name": "🔥 5 побед подряд", "desc": "Одержать 5 побед подряд", "reward": 100},
    "win_streak_10": {"name": "⚡ 10 побед подряд", "desc": "Одержать 10 побед подряд", "reward": 200},
    "win_streak_20": {"name": "💎 20 побед подряд", "desc": "Одержать 20 побед подряд", "reward": 500},
}

ACHIEVEMENTS_2_0 = {
    "duel_master": {"name": "⚔️ Мастер дуэлей", "desc": "50 побед в дуэлях", "reward": 300},
    "collector_20": {"name": "💎 Коллекционер 2.0", "desc": "Собрать 20 бойцов", "reward": 500},
    "legend_10000": {"name": "👑 Легенда 2.0", "desc": "10000 кубков", "reward": 1000},
    "star_500": {"name": "🌟 Звёздный игрок", "desc": "500 побед", "reward": 2000},
    "streak_10": {"name": "⚡ 10 побед подряд", "desc": "Винстрик 10", "reward": 300},
    "one_brawler_100": {"name": "🎯 Мастер одного бойца", "desc": "100 побед одним бойцом", "reward": 500},
}

WHEEL_REWARDS = [
    {"name": "50 монет", "emoji": "💰", "chance": 25, "type": "coins", "amount": 50},
    {"name": "100 монет", "emoji": "💰", "chance": 20, "type": "coins", "amount": 100},
    {"name": "200 монет", "emoji": "💰", "chance": 15, "type": "coins", "amount": 200},
    {"name": "10 гемов", "emoji": "💎", "chance": 10, "type": "gems", "amount": 10},
    {"name": "20 гемов", "emoji": "💎", "chance": 5, "type": "gems", "amount": 20},
    {"name": "50 жетонов", "emoji": "🎟️", "chance": 15, "type": "tokens", "amount": 50},
    {"name": "100 жетонов", "emoji": "🎟️", "chance": 8, "type": "tokens", "amount": 100},
    {"name": "Кольт", "emoji": "🤠", "chance": 2, "type": "brawler", "amount": "Кольт"},
]

QUIZ_QUESTIONS = [
    {"question": "Кто создал Brawl Stars?", "options": ["Supercell", "King", "Rovio", "EA"], "correct": 0},
    {"question": "Сколько бойцов было в релизе Brawl Stars?", "options": ["10", "15", "22", "30"], "correct": 2},
    {"question": "Какой боец стреляет кулаками?", "options": ["Шелли", "Булл", "Эль Примо", "Поко"], "correct": 2},
    {"question": "В каком году вышла Brawl Stars?", "options": ["2016", "2017", "2018", "2019"], "correct": 2},
    {"question": "Какой боец лечит союзников?", "options": ["Поко", "Шелли", "Кольт", "Брок"], "correct": 0},
    {"question": "Сколько гемов стоит Brawl Pass?", "options": ["100", "150", "169", "200"], "correct": 2},
    {"question": "Какой боец легендарный?", "options": ["Кольт", "Булл", "Леон", "Поко"], "correct": 2},
    {"question": "Что такое Starr Drop?", "options": ["Боец", "Скин", "Ящик", "Режим"], "correct": 2},
    {"question": "Какой боец может летать?", "options": ["Джанет", "Кольт", "Булл", "Поко"], "correct": 0},
    {"question": "Кто такой Бастер в Brawl Stars?", "options": ["Танк", "Стрелок", "Легендарный боец", "Скин"], "correct": 2},
    {"question": "Какой боец использует бомбы?", "options": ["Барли", "Поко", "Шелли", "Булл"], "correct": 0},
    {"question": "Какой боец умеет становиться невидимым?", "options": ["Леон", "Кроу", "Спайк", "Гриф"], "correct": 0},
    {"question": "Кто такой Спайк?", "options": ["Кактус", "Крокодил", "Ящерица", "Скелет"], "correct": 0},
    {"question": "Какой боец самый быстрый?", "options": ["Мортис", "Леон", "Кроу", "Макс"], "correct": 3},
    {"question": "Какой боец запускает ракеты?", "options": ["Брок", "Кольт", "Рико", "Эль Примо"], "correct": 0},
    {"question": "Кто такой Эдгар?", "options": ["Эдгар Гувер", "Эдгар По", "Боец Brawl Stars", "Всё выше"], "correct": 2},
    {"question": "Какой боец толкает врагов?", "options": ["Эль Примо", "Булл", "Фрэнк", "Все выше"], "correct": 3},
    {"question": "Какой боец создает клонов?", "options": ["Лола", "Бастер", "Гаса", "Мэнди"], "correct": 0},
    {"question": "Кто такой Фанг?", "options": ["Ниндзя", "Самурай", "Полицейский", "Рыцарь"], "correct": 0},
    {"question": "Сколько стоит Легендарный ящик?", "options": ["500", "800", "1000", "1500"], "correct": 2},
]
def load_all():
    global db, clubs, daily_tasks, season_data, quiz_data, wheel_data, shop_offers, vip_data, event_data, settings, sneak_data
    if os.path.exists(DB_FILE):
        with open(DB_FILE, "r") as f:
            db = json.load(f)
    if os.path.exists(CLUBS_FILE):
        with open(CLUBS_FILE, "r") as f:
            clubs = json.load(f)
    if os.path.exists(DAILY_FILE):
        with open(DAILY_FILE, "r") as f:
            daily_tasks = json.load(f)
    if os.path.exists(SEASON_FILE):
        with open(SEASON_FILE, "r") as f:
            season_data = json.load(f)
    if os.path.exists(QUIZ_FILE):
        with open(QUIZ_FILE, "r") as f:
            quiz_data = json.load(f)
    if os.path.exists(WHEEL_FILE):
        with open(WHEEL_FILE, "r") as f:
            wheel_data = json.load(f)
    if os.path.exists(SHOP_OFFERS_FILE):
        with open(SHOP_OFFERS_FILE, "r") as f:
            shop_offers = json.load(f)
    if os.path.exists(VIP_FILE):
        with open(VIP_FILE, "r") as f:
            vip_data = json.load(f)
    if os.path.exists(EVENT_FILE):
        with open(EVENT_FILE, "r") as f:
            event_data = json.load(f)
    if os.path.exists(SETTINGS_FILE):
        with open(SETTINGS_FILE, "r") as f:
            settings = json.load(f)
    if os.path.exists(SNEAK_FILE):
        with open(SNEAK_FILE, "r") as f:
            sneak_data = json.load(f)

def save_all():
    with open(DB_FILE, "w") as f:
        json.dump(db, f, indent=4)
    with open(CLUBS_FILE, "w") as f:
        json.dump(clubs, f, indent=4)
    with open(DAILY_FILE, "w") as f:
        json.dump(daily_tasks, f, indent=4)
    with open(SEASON_FILE, "w") as f:
        json.dump(season_data, f, indent=4)
    with open(QUIZ_FILE, "w") as f:
        json.dump(quiz_data, f, indent=4)
    with open(WHEEL_FILE, "w") as f:
        json.dump(wheel_data, f, indent=4)
    with open(SHOP_OFFERS_FILE, "w") as f:
        json.dump(shop_offers, f, indent=4)
    with open(VIP_FILE, "w") as f:
        json.dump(vip_data, f, indent=4)
    with open(EVENT_FILE, "w") as f:
        json.dump(event_data, f, indent=4)
    with open(SETTINGS_FILE, "w") as f:
        json.dump(settings, f, indent=4)
    with open(SNEAK_FILE, "w") as f:
        json.dump(sneak_data, f, indent=4)

def get_player(uid, name="Player"):
    uid = str(uid)
    if uid not in db:
        db[uid] = {
            "name": name,
            "trophies": 90,
            "coins": 500,
            "gems": 50,
            "brawlers": ["Шелли"],
            "selected_brawler": "Шелли",
            "brawler_wins": {},
            "brawler_trophies": {},
            "win_streak": 0,
            "max_win_streak": 0,
            "bp_tokens": 0,
            "claimed_levels": [],
            "claimed_premium_levels": [],
            "has_premium_bp": False,
            "club": None,
            "achievements": [],
            "login_streak": 1,
            "total_wins": 0,
            "total_losses": 0,
            "boxes_opened": 0,
            "mode_wins": {},
            "claimed_road": [],
            "skins": [],
            "claimed_daily": [],
            "last_daily": None,
            "season_level": 0,
            "claimed_season": [],
            "friends": [],
            "referrals": [],
            "invited_by": None,
            "brawler_levels": {},
            "power_points": 0,
            "last_wheel": None,
            "gifts_sent": 0,
            "last_gift_date": None,
            "quiz_score": 0,
            "quiz_completed": False,
            "last_quiz_date": None,
            "bank": 0,
            "bank_date": None,
            "season_trophies": 0,
            "custom_status": None,
            "shop_level": 1,
            "shop_xp": 0,
            "vip_type": None,
            "vip_until": None,
            "banned": False,
            "event_wins": 0,
            "boxes": {"обычный": 0, "большой": 0, "мега": 0, "легендарный": 0, "омега": 0, "баффи": 0},
            "buffs": {"баффи": 0},
            "selected_title": "Нет титула",
            "duel_wins": 0,
            "duel_losses": 0,
            "tournament_wins": 0,
            "promo_heroes_used": False,
        }
        save_all()
    return db[uid]

def is_allowed(uid):
    return uid in ALLOWED_USERS or uid in users_data.get("creators", [])

def get_rank(trophies):
    for rank in RANKS:
        if trophies >= rank["min_trophies"]:
            return rank
    return RANKS[0]

def get_player_status(trophies):
    for status in PLAYER_STATUSES:
        if trophies >= status["min_trophies"]:
            return status
    return PLAYER_STATUSES[0]

def get_brawler_rank(wins):
    for rank in BRAWLER_RANKS:
        if wins >= rank["min_wins"]:
            return rank
    return BRAWLER_RANKS[0]

def get_tier(trophies):
    return trophies // 25

def get_tier_name(tier):
    tier_names = {
        0: "Нет тира",
        1: "Бронза I", 2: "Бронза II", 3: "Бронза III", 4: "Бронза IV", 5: "Бронза V",
        6: "Серебро I", 7: "Серебро II", 8: "Серебро III", 9: "Серебро IV", 10: "Серебро V",
        11: "Золото I", 12: "Золото II", 13: "Золото III", 14: "Золото IV", 15: "Золото V",
        16: "Платина I", 17: "Платина II", 18: "Платина III", 19: "Платина IV", 20: "Платина V",
        21: "Алмаз I", 22: "Алмаз II", 23: "Алмаз III", 24: "Алмаз IV", 25: "Алмаз V",
        26: "Легенда I", 27: "Легенда II", 28: "Легенда III", 29: "Легенда IV", 30: "Легенда V",
        31: "Мастер I", 32: "Мастер II", 33: "Мастер III", 34: "Мастер IV", 35: "Мастер V",
        36: "Грандмастер I", 37: "Грандмастер II", 38: "Грандмастер III", 39: "Грандмастер IV", 40: "Грандмастер V",
        41: "Чемпион I", 42: "Чемпион II", 43: "Чемпион III", 44: "Чемпион IV", 45: "Чемпион V",
    }
    return tier_names.get(tier, f"Легендарный {tier - 45}" if tier >= 46 else f"Тир {tier}")

def is_vip_active(uid):
    p = get_player(uid)
    vip_until = p.get("vip_until")
    if not vip_until:
        return False
    try:
        return datetime.datetime.strptime(vip_until, "%Y-%m-%d") >= datetime.datetime.now().date()
    except:
        return False

def get_shop_level(shop_xp):
    for level, data in SHOP_LEVELS.items():
        if shop_xp >= data["xp_needed"]:
            return level
    return 1

def get_shop_discount(shop_xp):
    level = get_shop_level(shop_xp)
    return SHOP_LEVELS[level]["discount"]

def apply_discount(price, discount):
    return max(0, int(price * (1 - discount / 100)))

def get_club_level(club_data):
    xp = club_data.get("xp", 0)
    for level, data in CLUB_LEVELS.items():
        if xp >= data["xp_needed"]:
            return level
    return 1

def get_next_rank_info(trophies):
    for rank in RANKS:
        if trophies < rank["min_trophies"]:
            return f"{rank['min_trophies'] - trophies} кубков до {rank['name']} {rank['emoji']}"
    return "Максимальный ранг! 👑"

def add_box_to_inventory(uid, box_key, count=1):
    p = get_player(uid)
    if "boxes" not in p:
        p["boxes"] = {"обычный": 0, "большой": 0, "мега": 0, "легендарный": 0, "омега": 0, "баффи": 0}
    p["boxes"][box_key] = p["boxes"].get(box_key, 0) + count
    save_all()
    return p["boxes"][box_key]

def open_box(uid, box_key):
    p = get_player(uid)
    if p["boxes"].get(box_key, 0) <= 0:
        return None, "❌ У тебя нет таких ящиков!"
    if box_key == "баффи":
        p["boxes"]["баффи"] -= 1
        p["buffs"]["баффи"] = p["buffs"].get("баффи", 0) + 1
        save_all()
        return ["💫 Баффи активирован! (x1.5 кубков на 5-й победе подряд)"], None
    box_data = next((b for b in ALL_BOXES if b["key"] == box_key), None)
    if not box_data:
        return None, "❌ Ошибка!"
    p["boxes"][box_key] -= 1
    p["boxes_opened"] = p.get("boxes_opened", 0) + 1
    coins = random.randint(box_data["coins"][0], box_data["coins"][1])
    tokens = random.randint(box_data["tokens"][0], box_data["tokens"][1])
    power = random.randint(10, 50)
    brawler = None
    if random.random() < box_data["chance"]:
        avail = [b for b in ALL_BRAWLERS if b not in p["brawlers"]]
        if avail:
            brawler = random.choice(avail)
            p["brawlers"].append(brawler)
    p["coins"] += coins
    p["bp_tokens"] += tokens
    p["power_points"] = p.get("power_points", 0) + power
    save_all()
    rewards = [f"💰 {coins} монет", f"💪 {power} очков силы", f"🎟️ {tokens} жетонов БП"]
    if brawler:
        rewards.append(f"🥊 НОВЫЙ БОЕЦ: {brawler}!!!")
    return rewards, None

def check_achievements(uid):
    p = get_player(uid)
    unlocked = p.get("achievements", [])
    new = []
    checks = [
        ("first_win", p["total_wins"] >= 1),
        ("brawler_collector", len(p["brawlers"]) >= 5),
        ("rich", p["coins"] >= 5000),
        ("club_creator", p.get("club") and p["club"] in clubs and clubs[p["club"]]["owner"] == uid),
        ("club_member", bool(p.get("club"))),
        ("bp_master", p["bp_tokens"] // 100 >= 25),
        ("box_opener", p.get("boxes_opened", 0) >= 10),
        ("winner", p["total_wins"] >= 50),
        ("brawler_master", len(p["brawlers"]) >= len(ALL_BRAWLERS)),
        ("legendary", p["trophies"] >= 5000),
        ("bp_70", p["bp_tokens"] // 100 >= 70),
        ("win_streak_5", p.get("max_win_streak", 0) >= 5),
        ("win_streak_10", p.get("max_win_streak", 0) >= 10),
        ("win_streak_20", p.get("max_win_streak", 0) >= 20),
    ]
    for ach_id, condition in checks:
        if ach_id not in unlocked and condition:
            new.append(ach_id)
    for ach in new:
        if ach in ACHIEVEMENTS:
            p["coins"] += ACHIEVEMENTS[ach]["reward"]
            p["achievements"].append(ach)
            bot.send_message(int(uid), f"🎉 ДОСТИЖЕНИЕ: {ACHIEVEMENTS[ach]['name']}\n+{ACHIEVEMENTS[ach]['reward']}💰")
    if new:
        save_all()
    return new

def check_bp_rewards(uid):
    p = get_player(uid)
    lvl = p["bp_tokens"] // 100
    has_premium = p.get("has_premium_bp", False)
    claimed_free = p.get("claimed_levels", [])
    claimed_premium = p.get("claimed_premium_levels", [])
    rewards = []
    for level, reward in BP_FREE_REWARDS.items():
        if level <= lvl and level not in claimed_free:
            if reward["type"] == "coins":
                p["coins"] += reward["amount"]
                rewards.append(f"💰 {reward['amount']} (FREE)")
            elif reward["type"] == "gems":
                p["gems"] += reward["amount"]
                rewards.append(f"💎 {reward['amount']} (FREE)")
            elif reward["type"] == "power":
                p["power_points"] = p.get("power_points", 0) + reward["amount"]
                rewards.append(f"💪 {reward['amount']} очков силы (FREE)")
            elif reward["type"] == "box":
                add_box_to_inventory(uid, reward["key"])
                rewards.append(f"📦 {reward['name']} (FREE)")
            claimed_free.append(level)
            p["claimed_levels"] = claimed_free
    if has_premium:
        for level, reward in BP_PREMIUM_REWARDS.items():
            if level <= lvl and level not in claimed_premium:
                if reward["type"] == "coins":
                    p["coins"] += reward["amount"]
                    rewards.append(f"💰 {reward['amount']} (PREMIUM)")
                elif reward["type"] == "gems":
                    p["gems"] += reward["amount"]
                    rewards.append(f"💎 {reward['amount']} (PREMIUM)")
                elif reward["type"] == "power":
                    p["power_points"] = p.get("power_points", 0) + reward["amount"]
                    rewards.append(f"💪 {reward['amount']} очков силы (PREMIUM)")
                elif reward["type"] == "brawler":
                    if reward["name"] not in p["brawlers"]:
                        p["brawlers"].append(reward["name"])
                        rewards.append(f"🥊 {reward['name']} (PREMIUM)")
                    else:
                        p["coins"] += 200
                        rewards.append(f"💰 200 (боец уже есть)")
                elif reward["type"] == "box":
                    add_box_to_inventory(uid, reward["key"])
                    rewards.append(f"📦 {reward['name']} (PREMIUM)")
                claimed_premium.append(level)
                p["claimed_premium_levels"] = claimed_premium
        for level, extra in BP_PREMIUM_EXTRA.items():
            if level <= lvl and level not in claimed_premium:
                if extra["type"] == "gems":
                    p["gems"] += extra["amount"]
                    rewards.append(f"💎 +{extra['amount']} (бонус)")
                elif extra["type"] == "coins":
                    p["coins"] += extra["amount"]
                    rewards.append(f"💰 +{extra['amount']} (бонус)")
                elif extra["type"] == "power":
                    p["power_points"] = p.get("power_points", 0) + extra["amount"]
                    rewards.append(f"💪 +{extra['amount']} очков силы (бонус)")
                claimed_premium.append(level)
                p["claimed_premium_levels"] = claimed_premium
    if rewards:
        save_all()
        bot.send_message(int(uid), "🎁 НАГРАДЫ БП:\n" + "\n".join(rewards))
    return rewards

def check_road_rewards(uid):
    p = get_player(uid)
    trophies = p["trophies"]
    claimed = p.get("claimed_road", [])
    rewards = []
    for trophy, reward in ROAD_REWARDS.items():
        if trophy <= trophies and trophy not in claimed:
            if reward["type"] == "coins":
                p["coins"] += reward["amount"]
                rewards.append(f"💰 {reward['amount']}")
            elif reward["type"] == "gems":
                p["gems"] += reward["amount"]
                rewards.append(f"💎 {reward['amount']}")
            elif reward["type"] == "brawler":
                if reward["name"] not in p["brawlers"]:
                    p["brawlers"].append(reward["name"])
                    rewards.append(f"🥊 {reward['name']}!!!")
                else:
                    p["coins"] += 200
                    rewards.append(f"💰 200 (боец уже есть)")
            claimed.append(trophy)
            p["claimed_road"] = claimed
    if rewards:
        save_all()
        bot.send_message(int(uid), "🎁 ПУТЬ К СЛАВЕ:\n" + "\n".join(rewards))
    return rewards

def generate_daily_offers():
    available = [b for b in ALL_BRAWLERS if b != "Шелли"]
    return {
        "brawler": {"name": random.choice(available), "price": random.randint(300, 1500), "discount": random.randint(30, 60)},
        "skin": {"name": random.choice(ALL_SKINS)["name"], "price": random.randint(150, 500), "discount": random.randint(20, 50)},
        "box": {"name": random.choice(ALL_BOXES)["name"], "price": random.randint(80, 800), "discount": random.randint(20, 50), "key": random.choice(ALL_BOXES)["key"]},
        "coins": {"amount": random.choice([200, 500, 1000, 2000]), "price": random.randint(100, 600), "discount": random.randint(20, 50)},
        "updated": datetime.datetime.now().strftime("%Y-%m-%d")
    }

def check_offers_update():
    today = datetime.datetime.now().strftime("%Y-%m-%d")
    if not shop_offers or shop_offers.get("daily", {}).get("updated") != today:
        shop_offers["daily"] = generate_daily_offers()
        shop_offers["season"] = generate_season_offers()
        shop_offers["hot"] = generate_hot_offer()
        shop_offers["trophy"] = generate_trophy_shop()
        save_all()
        return True
    return False

def generate_season_offers():
    offers = []
    for _ in range(3):
        if random.random() < 0.5:
            offers.append({
                "type": "brawler",
                "name": random.choice([b for b in ALL_BRAWLERS if b != "Шелли"]),
                "price": random.choice([300, 500, 800, 1200]),
                "discount": random.randint(10, 30),
                "emoji": "🥊"
            })
        else:
            skin = random.choice(ALL_SKINS)
            offers.append({
                "type": "skin",
                "name": skin["name"],
                "brawler": skin["brawler"],
                "price": int(skin["price"] * random.uniform(0.5, 0.7)),
                "discount": random.randint(10, 30),
                "emoji": skin["emoji"]
            })
    return offers

def generate_hot_offer():
    if random.random() < 0.5:
        return {
            "type": "brawler",
            "name": random.choice([b for b in ALL_BRAWLERS if b != "Шелли"]),
            "price": random.choice([100, 200, 300, 500]),
            "discount": random.randint(60, 80),
            "emoji": "🔥",
            "time": (datetime.datetime.now() + datetime.timedelta(hours=4)).strftime("%H:%M")
        }
    else:
        skin = random.choice(ALL_SKINS)
        return {
            "type": "skin",
            "name": skin["name"],
            "brawler": skin["brawler"],
            "price": int(skin["price"] * random.uniform(0.2, 0.4)),
            "discount": random.randint(60, 80),
            "emoji": "🔥",
            "time": (datetime.datetime.now() + datetime.timedelta(hours=4)).strftime("%H:%M")
        }

def generate_trophy_shop():
    return [
        {"name": "Обычный ящик", "price": 50, "emoji": "📦", "key": "обычный"},
        {"name": "Большой ящик", "price": 100, "emoji": "📦", "key": "большой"},
        {"name": "Мега ящик", "price": 200, "emoji": "🎁", "key": "мега"},
        {"name": "Случайный скин", "price": 300, "emoji": "👕", "key": "skin"},
        {"name": "Легендарный ящик", "price": 500, "emoji": "🌟", "key": "легендарный"},
    ]

def generate_daily_tasks():
    return [
        {"id": "win_3", "name": "Победи в 3 боях", "target": 3, "reward": 50, "type": "wins", "tokens": 30},
        {"id": "win_5", "name": "Победи в 5 боях", "target": 5, "reward": 100, "type": "wins", "tokens": 50},
        {"id": "open_2", "name": "Открой 2 ящика", "target": 2, "reward": 75, "type": "boxes", "tokens": 20},
        {"id": "play_5", "name": "Сыграй 5 боёв", "target": 5, "reward": 60, "type": "games", "tokens": 25},
        {"id": "trophies_30", "name": "Заработай 30 кубков", "target": 30, "reward": 120, "type": "trophies", "tokens": 40},
    ]

def get_daily_tasks(uid):
    today = datetime.datetime.now().strftime("%Y-%m-%d")
    if uid not in daily_tasks or daily_tasks[uid].get("date") != today:
        daily_tasks[uid] = {"date": today, "tasks": random.sample(generate_daily_tasks(), 3), "progress": {}, "claimed": []}
        save_all()
    return daily_tasks[uid]

def check_daily_progress(uid, task_type, amount):
    data = get_daily_tasks(uid)
    for task in data["tasks"]:
        if task["type"] == task_type and task["id"] not in data.get("claimed", []):
            data["progress"][task["id"]] = data["progress"].get(task["id"], 0) + amount
            if data["progress"][task["id"]] >= task["target"]:
                p = get_player(uid)
                p["coins"] += task["reward"]
                p["bp_tokens"] += task.get("tokens", 0)
                data["claimed"].append(task["id"])
                save_all()
                bot.send_message(int(uid), f"✅ Задание выполнено: {task['name']}!\n+{task['reward']}💰 +{task.get('tokens', 0)}🎟️")
# ==================== /GETID ====================
@bot.message_handler(commands=['getid'])
def get_file_id(m):
    if m.from_user.id != ADMIN_ID:
        bot.reply_to(m, "❌ Только для админа!")
        return
    bot.reply_to(m, "📸 Отправь мне фото, и я дам его ID")
    bot.register_next_step_handler(m, process_photo_id)

def process_photo_id(m):
    if m.photo:
        file_id = m.photo[-1].file_id
        bot.reply_to(m, f"✅ ID фото:\n`{file_id}`", parse_mode="Markdown")
        print(f"📸 Новый ID фото: {file_id}")
    else:
        bot.reply_to(m, "❌ Это не фото! Отправь изображение.")

# ==================== СНИК ПИКИ (ДЛЯ ИЗБРАННЫХ) ====================
@bot.message_handler(commands=['add_sneak'])
def add_sneak(m):
    if m.from_user.id != ADMIN_ID:
        bot.reply_to(m, "❌ Только для админа!")
        return
    try:
        text = m.text.replace("/add_sneak", "").strip()
        if len(text) < 5:
            bot.reply_to(m, "❌ Слишком коротко!")
            return
        if "sneaks" not in sneak_data:
            sneak_data["sneaks"] = []
        sneak_data["sneaks"].append({
            "id": len(sneak_data.get("sneaks", [])) + 1,
            "text": text,
            "date": datetime.datetime.now().strftime("%d.%m.%Y %H:%M"),
            "likes": 0,
            "dislikes": 0,
            "voted": []
        })
        save_all()
        for uid in ALLOWED_USERS:
            try:
                bot.send_message(uid, f"📰 НОВАЯ СНИК ПИКА!\n\n{text}")
            except:
                pass
        bot.reply_to(m, "✅ Сник пика добавлена и отправлена всем!")
    except:
        bot.reply_to(m, "❌ /add_sneak [текст]")

@bot.message_handler(func=lambda m: m.text == "📰 Сник пики")
def sneak_menu(m):
    uid = m.from_user.id
    if uid not in ALLOWED_USERS:
        bot.send_message(m.chat.id, "❌ У тебя нет доступа к сник пикам!")
        return
    sneaks = sneak_data.get("sneaks", [])
    if not sneaks:
        bot.send_message(m.chat.id, "❌ Пока нет сник пик.")
        return
    text = "📰 СНИК ПИКИ\n\n"
    for sneak in sneaks[-10:]:
        text += f"🔹 {sneak['text']}\n📅 {sneak['date']}\n👍 {sneak.get('likes', 0)} | 👎 {sneak.get('dislikes', 0)}\n\n"
    markup = types.InlineKeyboardMarkup()
    markup.add(types.InlineKeyboardButton("👍 Лайк", callback_data="sneak_like"))
    markup.add(types.InlineKeyboardButton("👎 Дизлайк", callback_data="sneak_dislike"))
    bot.send_message(m.chat.id, text, reply_markup=markup)

@bot.callback_query_handler(func=lambda call: call.data.startswith("sneak_"))
def sneak_vote(call):
    uid = call.from_user.id
    if uid not in ALLOWED_USERS:
        bot.answer_callback_query(call.id, "❌ Нет доступа!", show_alert=True)
        return
    action = call.data.replace("sneak_", "")
    sneaks = sneak_data.get("sneaks", [])
    if not sneaks:
        bot.answer_callback_query(call.id, "❌ Нет сник пик!", show_alert=True)
        return
    latest = sneaks[-1]
    if uid in latest.get("voted", []):
        bot.answer_callback_query(call.id, "❌ Ты уже голосовал!", show_alert=True)
        return
    if action == "like":
        latest["likes"] = latest.get("likes", 0) + 1
        bot.answer_callback_query(call.id, "👍 Спасибо за лайк!")
    else:
        latest["dislikes"] = latest.get("dislikes", 0) + 1
        bot.answer_callback_query(call.id, "👎 Спасибо за фидбек!")
    if "voted" not in latest:
        latest["voted"] = []
    latest["voted"].append(uid)
    save_all()
    sneak_menu(call.message)

# ==================== ДОБАВЛЕНИЕ КРЕАТОРОВ ====================
@bot.message_handler(commands=['add_creator'])
def add_creator(m):
    if m.from_user.id != ADMIN_ID:
        bot.reply_to(m, "❌ Только для админа!")
        return
    try:
        uid = int(m.text.split()[1])
        if uid not in ALLOWED_USERS:
            ALLOWED_USERS.append(uid)
            save_all()
            bot.reply_to(m, f"✅ Креатор {uid} добавлен!")
        else:
            bot.reply_to(m, "❌ Уже в списке!")
    except:
        bot.reply_to(m, "❌ /add_creator [ID]")

# ==================== СТАРТ ====================
@bot.message_handler(commands=['start'])
def start(m):
    uid = m.from_user.id
    name = m.from_user.first_name
    if uid not in ALLOWED_USERS:
        bot.send_message(m.chat.id, "❌ У тебя нет доступа к этому боту!")
        return
    markup = types.ReplyKeyboardMarkup(resize_keyboard=True)
    markup.add("⛺ Лобби", "⚔️ В бой!", "🎟️ Brawl Pass")
    markup.add("🛒 Магазин", "👕 Магазин скинов", "🏢 Клубы")
    markup.add("🏆 Топ", "🏅 Достижения", "📜 Путь к славе")
    markup.add("📋 Ежедневные задания", "🎰 Ежедневные бонусы", "👤 Мой профиль")
    markup.add("🥊 Мои бойцы", "⭐ VIP", "🎯 Ивент")
    markup.add("📦 Ящики", "📰 Сник пики")
    if uid == ADMIN_ID:
        markup.add("⚙️ Админка")
    text = f"👋 Привет, {name}!\n\n📰 Здесь ты узнаешь о новых обновлениях Brawl Stars РАНЬШЕ ВСЕХ!\n🔥 Контент только для избранных!"
    bot.send_photo(m.chat.id, IMAGES["lobby"], caption=text, reply_markup=markup)

# ==================== ЛОББИ ====================
@bot.message_handler(func=lambda m: m.text == "⛺ Лобби" and m.chat.type == "private")
def lobby(m):
    uid = str(m.from_user.id)
    p = get_player(uid)
    rank = get_rank(p["trophies"])
    status = get_player_status(p["trophies"])
    custom = p.get("custom_status")
    display = custom if custom else f"{status['emoji']} {status['name']}"
    vip = "⭐ " if is_vip_active(uid) else ""
    selected = p.get("selected_brawler", "Шелли")
    brawler_wins = p.get("brawler_wins", {}).get(selected, 0)
    brank = get_brawler_rank(brawler_wins)
    title = p.get("selected_title", "Нет титула")
    tier = get_tier(p["trophies"])
    tier_name = get_tier_name(tier)
    season_trophies = p.get("season_trophies", 0)
    text = (f"sak4ratatar 、♡、｀ヽ｀ɞ、ヽヽ、｀、ヽ♡｀ヽ、♡、｀ヽ｀ɞ、ヽヽ、｀、ヽ♡｀ヽ\n"
            f"{vip}🏆 Кубки: {p['trophies']}\n"
            f"📊 Тир: {tier} ({tier_name})\n"
            f"{rank['emoji']} Ранг: {rank['name']}\n"
            f"🏷️ Титул: {title}\n"
            f"📛 Статус: {display}\n"
            f"💰 Монеты: {p['coins']} | 💎 Гемы: {p['gems']}\n"
            f"🥊 Бойцов: {len(p['brawlers'])} | Выбран: {selected} {brank['emoji']}\n"
            f"💪 Очков силы: {p.get('power_points', 0)}\n"
            f"🔥 Винстрик: {p.get('win_streak', 0)} | Макс: {p.get('max_win_streak', 0)}\n"
            f"📊 Сезонных кубков: {season_trophies}\n"
            f"🏅 Достижений: {len(p.get('achievements', []))}")
    bot.send_photo(m.chat.id, IMAGES["lobby"], caption=text)

# ==================== БОЙ ====================
@bot.message_handler(func=lambda m: m.text == "⚔️ В бой!" and m.chat.type == "private")
def fight_menu(m):
    markup = types.ReplyKeyboardMarkup(resize_keyboard=True)
    markup.add("🎯 Ограбление", "💀 Нокаут", "⚽ Бравлбол")
    markup.add("🏴‍☠️ Шоудаун", "◀️ Назад")
    bot.send_message(m.chat.id, "🎮 Выбери режим боя:", reply_markup=markup)

@bot.message_handler(func=lambda m: m.text in ["🎯 Ограбление", "💀 Нокаут", "⚽ Бравлбол", "🏴‍☠️ Шоудаун"] and m.chat.type == "private")
def fight(m):
    uid = str(m.from_user.id)
    p = get_player(uid)
    if p.get("banned", False):
        bot.reply_to(m, "❌ Ты забанен!")
        return
    modes = {
        "🎯 Ограбление": {"trophies": 10, "tokens": 100, "emoji": "🎯"},
        "💀 Нокаут": {"trophies": 12, "tokens": 120, "emoji": "💀"},
        "⚽ Бравлбол": {"trophies": 10, "tokens": 110, "emoji": "⚽"},
        "🏴‍☠️ Шоудаун": {"trophies": 15, "tokens": 140, "emoji": "🏴‍☠️"},
    }
    mode = modes[m.text]
    mode_name = m.text.split()[1:]
    mode_name = " ".join(mode_name)
    win_chance = 0.50
    if p.get("win_streak", 0) >= 5 and p.get("buffs", {}).get("баффи", 0) > 0:
        win_chance = 0.60
    if random.random() < win_chance:
        trophies = mode["trophies"]
        if is_vip_active(uid):
            trophies = int(trophies * 1.5)
        if p.get("win_streak", 0) >= 5 and p.get("buffs", {}).get("баффи", 0) > 0:
            trophies = int(trophies * 1.5)
            p["buffs"]["баффи"] -= 1
        selected = p.get("selected_brawler", "Шелли")
        if "brawler_trophies" not in p:
            p["brawler_trophies"] = {}
        p["brawler_trophies"][selected] = p["brawler_trophies"].get(selected, 90) + trophies
        if p["brawler_trophies"][selected] > 1000:
            p["season_trophies"] = p.get("season_trophies", 0) + trophies
        p["trophies"] += trophies
        p["bp_tokens"] += mode["tokens"]
        p["coins"] += random.choice([30, 50, 80])
        p["total_wins"] = p.get("total_wins", 0) + 1
        p["win_streak"] = p.get("win_streak", 0) + 1
        if p["win_streak"] > p.get("max_win_streak", 0):
            p["max_win_streak"] = p["win_streak"]
        p["brawler_wins"][selected] = p["brawler_wins"].get(selected, 0) + 1
        if event_data.get("active", False):
            event_data["progress"] = event_data.get("progress", 0) + 1
            players = event_data.get("players", {})
            players[uid] = players.get(uid, 0) + 1
            event_data["players"] = players
            save_all()
        check_daily_progress(uid, "wins", 1)
        check_daily_progress(uid, "games", 1)
        check_daily_progress(uid, "trophies", trophies)
        save_all()
        check_bp_rewards(uid)
        check_achievements(uid)
        check_road_rewards(uid)
        streak_text = f"🔥 Винстрик: {p['win_streak']}!" if p['win_streak'] >= 3 else ""
        bot.reply_to(m, f"🎉 Победа в {mode_name}!\n+{trophies}🏆, +{mode['tokens']}🎟️\n{streak_text}")
    else:
        lost = random.randint(3, 7)
        selected = p.get("selected_brawler", "Шелли")
        if "brawler_trophies" in p and selected in p["brawler_trophies"]:
            p["brawler_trophies"][selected] = max(0, p["brawler_trophies"][selected] - lost)
        p["trophies"] = max(0, p["trophies"] - lost)
        p["total_losses"] = p.get("total_losses", 0) + 1
        p["win_streak"] = 0
        save_all()
        bot.reply_to(m, f"💔 Поражение в {mode_name}!\n-{lost}🏆\n❌ Винстрик сброшен!")

# ==================== BRAWL PASS ====================
@bot.message_handler(func=lambda m: m.text == "🎟️ Brawl Pass" and m.chat.type == "private")
def bp_menu(m):
    uid = str(m.from_user.id)
    p = get_player(uid)
    lvl = p["bp_tokens"] // 100
    has = p.get("has_premium_bp", False)
    season = get_season_brawlers()
    brawler_30 = season[30]["name"]
    brawler_70 = season[70]["name"]
    text = f"🎟️ BRAWL PASS 2.0\n\n📊 Уровень: {lvl}/70\n🎯 До след.: {100 - (p['bp_tokens'] % 100)} жетонов\n\n"
    text += "💎 PREMIUM" if has else "⬜ FREE\n\nКупи PREMIUM за 100⭐ и получи:\n"
    text += f"🥊 {brawler_30} на 30 ур.\n"
    text += f"🎸 {brawler_70} на 70 ур.\n"
    text += "💰 В 2 раза больше наград!"
    markup = types.InlineKeyboardMarkup()
    if not has:
        markup.add(types.InlineKeyboardButton("💎 Купить PREMIUM (100⭐)", callback_data="bp_buy"))
    markup.add(types.InlineKeyboardButton("📊 Мои награды", callback_data="bp_rewards"))
    bot.send_photo(m.chat.id, IMAGES["bp"], caption=text, reply_markup=markup)

@bot.callback_query_handler(func=lambda call: call.data == "bp_buy")
def bp_buy(call):
    bot.send_message(call.message.chat.id, f"💎 Отправь 100⭐ на @sak4ratatar105 с ID: {call.from_user.id}\nПосле оплаты админ активирует!")
    bot.send_message(ADMIN_ID, f"📢 Игрок {call.from_user.first_name} ({call.from_user.id}) хочет PREMIUM БП!")

@bot.callback_query_handler(func=lambda call: call.data == "bp_rewards")
def bp_rewards(call):
    uid = str(call.from_user.id)
    p = get_player(uid)
    lvl = p["bp_tokens"] // 100
    season = get_season_brawlers()
    brawler_30 = season[30]["name"]
    brawler_70 = season[70]["name"]
    text = f"📊 МОИ НАГРАДЫ\n\nУровень: {lvl}/70\n\n📋 FREE:\n"
    for level, reward in BP_FREE_REWARDS.items():
        if level <= lvl:
            status = "✅" if level in p.get("claimed_levels", []) else "⏳"
            if reward["type"] == "coins":
                text += f"{status} Ур.{level}: {reward['amount']}💰\n"
            elif reward["type"] == "gems":
                text += f"{status} Ур.{level}: {reward['amount']}💎\n"
            elif reward["type"] == "power":
                text += f"{status} Ур.{level}: {reward['amount']}💪\n"
            elif reward["type"] == "box":
                text += f"{status} Ур.{level}: 🎁 {reward['name']}\n"
    if p.get("has_premium_bp", False):
        text += "\n💎 PREMIUM:\n"
        for level, reward in BP_PREMIUM_REWARDS.items():
            if level <= lvl:
                status = "✅" if level in p.get("claimed_premium_levels", []) else "⏳"
                if reward["type"] == "coins":
                    text += f"{status} Ур.{level}: {reward['amount']}💰\n"
                elif reward["type"] == "gems":
                    text += f"{status} Ур.{level}: {reward['amount']}💎\n"
                elif reward["type"] == "power":
                    text += f"{status} Ур.{level}: {reward['amount']}💪\n"
                elif reward["type"] == "brawler":
                    bname = brawler_30 if level == 30 else brawler_70 if level == 70 else reward["name"]
                    text += f"{status} Ур.{level}: 🥊{bname}\n"
                elif reward["type"] == "box":
                    text += f"{status} Ур.{level}: 🎁 {reward['name']}\n"
    bot.edit_message_text(text, call.message.chat.id, call.message.message_id)
  # ==================== МАГАЗИН ====================
@bot.message_handler(func=lambda m: m.text == "🛒 Магазин" and m.chat.type == "private")
def shop_menu(m):
    uid = str(m.from_user.id)
    p = get_player(uid)
    check_offers_update()
    discount = get_shop_discount(p.get("shop_xp", 0)) + (20 if is_vip_active(uid) else 0)
    level = get_shop_level(p.get("shop_xp", 0))
    markup = types.InlineKeyboardMarkup(row_width=2)
    markup.add(
        types.InlineKeyboardButton("📅 Ежедневные", callback_data="shop_daily"),
        types.InlineKeyboardButton("🎯 Сезонные", callback_data="shop_season"),
        types.InlineKeyboardButton("⚡ Горячие", callback_data="shop_hot"),
        types.InlineKeyboardButton("🏆 Трофейные", callback_data="shop_trophy"),
        types.InlineKeyboardButton("💎 Премиум", callback_data="shop_premium")
    )
    text = f"🛒 МАГАЗИН\n\n━━━━━━━━━━━━━━━━━━━━━\n📊 Твоя скидка: {discount}%\n"
    if is_vip_active(uid):
        text += f"⭐ VIP бонус: +20%\n"
    text += f"🏰 Уровень магазина: {level}\n━━━━━━━━━━━━━━━━━━━━━\n\nВыбери раздел:"
    bot.send_photo(m.chat.id, IMAGES["shop"], caption=text, reply_markup=markup)

@bot.callback_query_handler(func=lambda call: call.data == "shop_daily")
def shop_daily(call):
    uid = str(call.from_user.id)
    p = get_player(uid)
    discount = get_shop_discount(p.get("shop_xp", 0)) + (20 if is_vip_active(uid) else 0)
    daily = shop_offers.get("daily", {})
    text = f"📅 ЕЖЕДНЕВНЫЕ ПРЕДЛОЖЕНИЯ\n\n🔄 Обновятся в 00:00\n💰 Твоя скидка: {discount}%\n\n"
    b = daily.get("brawler", {})
    fp = apply_discount(b.get("price", 0), discount + b.get("discount", 0))
    text += f"{b.get('emoji', '🥊')} БОЕЦ ДНЯ\n{b.get('name', 'Нет')}\nЦена: {fp}💰 (скидка {discount + b.get('discount', 0)}%)\n\n"
    s = daily.get("skin", {})
    fp = apply_discount(s.get("price", 0), discount + s.get("discount", 0))
    text += f"{s.get('emoji', '👕')} СКИН ДНЯ\n{s.get('name', 'Нет')}\nЦена: {fp}💎 (скидка {discount + s.get('discount', 0)}%)\n\n"
    bx = daily.get("box", {})
    fp = apply_discount(bx.get("price", 0), discount + bx.get("discount", 0))
    text += f"{bx.get('emoji', '📦')} ЯЩИК ДНЯ\n{bx.get('name', 'Нет')}\nЦена: {fp}💰 (скидка {discount + bx.get('discount', 0)}%)\n\n"
    c = daily.get("coins", {})
    fp = apply_discount(c.get("price", 0), discount + c.get("discount", 0))
    text += f"{c.get('emoji', '💰')} НАБОР МОНЕТ\n{c.get('amount', 0)} монет\nЦена: {fp}💰 (скидка {discount + c.get('discount', 0)}%)\n"
    markup = types.InlineKeyboardMarkup(row_width=2)
    markup.add(
        types.InlineKeyboardButton(f"{b.get('emoji', '🥊')} {b.get('name', '')}", callback_data="shop_buy_daily_brawler"),
        types.InlineKeyboardButton(f"{s.get('emoji', '👕')} {s.get('name', '')}", callback_data="shop_buy_daily_skin"),
        types.InlineKeyboardButton(f"{bx.get('emoji', '📦')} {bx.get('name', '')}", callback_data="shop_buy_daily_box"),
        types.InlineKeyboardButton(f"{c.get('emoji', '💰')} Набор", callback_data="shop_buy_daily_coins"),
        types.InlineKeyboardButton("◀️ Назад", callback_data="shop_back")
    )
    bot.edit_message_text(text, call.message.chat.id, call.message.message_id, reply_markup=markup)

@bot.callback_query_handler(func=lambda call: call.data == "shop_season")
def shop_season(call):
    uid = str(call.from_user.id)
    p = get_player(uid)
    discount = get_shop_discount(p.get("shop_xp", 0)) + (20 if is_vip_active(uid) else 0)
    season = shop_offers.get("season", [])
    text = f"🎯 СЕЗОННЫЕ ПРЕДЛОЖЕНИЯ\n\n⏰ Действуют до конца сезона\n💰 Твоя скидка: {discount}%\n\n"
    markup = types.InlineKeyboardMarkup(row_width=1)
    for i, offer in enumerate(season):
        if offer["type"] == "brawler":
            fp = apply_discount(offer.get("price", 0), discount + offer.get("discount", 0))
            text += f"{i+1}. {offer.get('emoji', '🥊')} {offer['name']}\nЦена: {fp}💰 (скидка {discount + offer.get('discount', 0)}%)\n\n"
            markup.add(types.InlineKeyboardButton(f"{offer.get('emoji', '🥊')} {offer['name']} ({fp}💰)", callback_data=f"shop_buy_season_{i}"))
        else:
            fp = apply_discount(offer.get("price", 0), discount + offer.get("discount", 0))
            text += f"{i+1}. {offer.get('emoji', '👕')} {offer['name']}\nЦена: {fp}💎 (скидка {discount + offer.get('discount', 0)}%)\n\n"
            markup.add(types.InlineKeyboardButton(f"{offer.get('emoji', '👕')} {offer['name']} ({fp}💎)", callback_data=f"shop_buy_season_{i}"))
    markup.add(types.InlineKeyboardButton("◀️ Назад", callback_data="shop_back"))
    bot.edit_message_text(text, call.message.chat.id, call.message.message_id, reply_markup=markup)

@bot.callback_query_handler(func=lambda call: call.data == "shop_hot")
def shop_hot(call):
    uid = str(call.from_user.id)
    p = get_player(uid)
    discount = get_shop_discount(p.get("shop_xp", 0)) + (20 if is_vip_active(uid) else 0)
    hot = shop_offers.get("hot", {})
    text = f"⚡ ГОРЯЧЕЕ ПРЕДЛОЖЕНИЕ\n\n⏰ Действует до {hot.get('time', '00:00')}\n💰 Твоя скидка: {discount}%\n\n"
    if hot.get("type") == "brawler":
        fp = apply_discount(hot.get("price", 0), discount + hot.get("discount", 0))
        text += f"{hot.get('emoji', '🔥')} {hot.get('name', '')}\nЦена: {fp}💰 (скидка {discount + hot.get('discount', 0)}%)\n\n"
        markup = types.InlineKeyboardMarkup()
        markup.add(types.InlineKeyboardButton(f"🔥 Купить {hot.get('name', '')} ({fp}💰)", callback_data="shop_buy_hot"))
    else:
        fp = apply_discount(hot.get("price", 0), discount + hot.get("discount", 0))
        text += f"{hot.get('emoji', '🔥')} {hot.get('name', '')}\nЦена: {fp}💎 (скидка {discount + hot.get('discount', 0)}%)\n\n"
        markup = types.InlineKeyboardMarkup()
        markup.add(types.InlineKeyboardButton(f"🔥 Купить {hot.get('name', '')} ({fp}💎)", callback_data="shop_buy_hot"))
    markup.add(types.InlineKeyboardButton("◀️ Назад", callback_data="shop_back"))
    bot.edit_message_text(text, call.message.chat.id, call.message.message_id, reply_markup=markup)

@bot.callback_query_handler(func=lambda call: call.data == "shop_trophy")
def shop_trophy(call):
    uid = str(call.from_user.id)
    p = get_player(uid)
    season_trophies = p.get("season_trophies", 0)
    trophy_shop = shop_offers.get("trophy", generate_trophy_shop())
    text = f"🏆 ТРОФЕЙНЫЙ МАГАЗИН\n\n📊 У тебя: {season_trophies} сезонных кубков\n\n🎁 ДОСТУПНЫЕ ТОВАРЫ:\n\n"
    markup = types.InlineKeyboardMarkup(row_width=1)
    for item in trophy_shop:
        text += f"{item['emoji']} {item['name']} — {item['price']}🏆\n"
        if season_trophies >= item["price"]:
            markup.add(types.InlineKeyboardButton(f"{item['emoji']} {item['name']} ({item['price']}🏆)", callback_data=f"shop_buy_trophy_{item['key']}"))
        else:
            text += f"🔒 Нужно {item['price']}🏆\n"
        text += "\n"
    markup.add(types.InlineKeyboardButton("◀️ Назад", callback_data="shop_back"))
    bot.edit_message_text(text, call.message.chat.id, call.message.message_id, reply_markup=markup)

@bot.callback_query_handler(func=lambda call: call.data == "shop_premium")
def shop_premium(call):
    uid = str(call.from_user.id)
    p = get_player(uid)
    text = f"💎 ПРЕМИУМ МАГАЗИН\n\n🎁 ТОВАРЫ ТОЛЬКО ЗА ГЕМЫ:\n\n"
    markup = types.InlineKeyboardMarkup(row_width=1)
    for skin in ALL_SKINS:
        if skin["name"] not in p.get("skins", []):
            if skin["brawler"] in p["brawlers"]:
                text += f"{skin['emoji']} {skin['name']} — {skin['price']}💎\n"
                markup.add(types.InlineKeyboardButton(f"{skin['emoji']} {skin['name']} ({skin['price']}💎)", callback_data=f"shop_buy_premium_skin_{skin['name']}"))
            else:
                text += f"🔒 {skin['emoji']} {skin['name']} (нужен {skin['brawler']}) — {skin['price']}💎\n"
    text += "\n🚀 БУСТЫ:\n"
    boosts = [
        {"name": "x2 кубки (1 час)", "price": 50, "emoji": "⚡", "type": "boost_trophies"},
        {"name": "x2 монеты (1 час)", "price": 30, "emoji": "💰", "type": "boost_coins"},
        {"name": "x2 жетоны БП (1 час)", "price": 40, "emoji": "🎟️", "type": "boost_tokens"},
    ]
    for boost in boosts:
        text += f"{boost['emoji']} {boost['name']} — {boost['price']}💎\n"
        markup.add(types.InlineKeyboardButton(f"{boost['emoji']} {boost['name']} ({boost['price']}💎)", callback_data=f"shop_buy_premium_{boost['type']}"))
    markup.add(types.InlineKeyboardButton("◀️ Назад", callback_data="shop_back"))
    bot.edit_message_text(text, call.message.chat.id, call.message.message_id, reply_markup=markup)

@bot.callback_query_handler(func=lambda call: call.data == "shop_back")
def shop_back(call):
    shop_menu(call.message)

@bot.callback_query_handler(func=lambda call: call.data.startswith("shop_buy_daily_"))
def shop_buy_daily(call):
    uid = str(call.from_user.id)
    p = get_player(uid)
    item_type = call.data.replace("shop_buy_daily_", "")
    discount = get_shop_discount(p.get("shop_xp", 0)) + (20 if is_vip_active(uid) else 0)
    daily = shop_offers.get("daily", {})
    if item_type == "brawler":
        item = daily.get("brawler", {})
        price = apply_discount(item.get("price", 0), discount + item.get("discount", 0))
        if p["coins"] < price:
            bot.answer_callback_query(call.id, f"❌ Нужно {price}💰", show_alert=True)
            return
        if item.get("name") in p["brawlers"]:
            bot.answer_callback_query(call.id, "❌ Уже есть!", show_alert=True)
            return
        p["coins"] -= price
        p["brawlers"].append(item.get("name"))
        p["shop_xp"] = p.get("shop_xp", 0) + 50
        save_all()
        bot.answer_callback_query(call.id, f"✅ Куплен {item.get('name')}!")
        bot.send_message(call.message.chat.id, f"🎉 Ты купил бойца - {item.get('name')}!")
    elif item_type == "skin":
        item = daily.get("skin", {})
        price = apply_discount(item.get("price", 0), discount + item.get("discount", 0))
        if p["gems"] < price:
            bot.answer_callback_query(call.id, f"❌ Нужно {price}💎", show_alert=True)
            return
        if item.get("name") in p.get("skins", []):
            bot.answer_callback_query(call.id, "❌ Уже есть!", show_alert=True)
            return
        if item.get("brawler") not in p["brawlers"]:
            bot.answer_callback_query(call.id, f"❌ Нужен {item.get('brawler')}!", show_alert=True)
            return
        p["gems"] -= price
        if "skins" not in p:
            p["skins"] = []
        p["skins"].append(item.get("name"))
        p["shop_xp"] = p.get("shop_xp", 0) + 50
        save_all()
        bot.answer_callback_query(call.id, f"✅ Куплен {item.get('name')}!")
        bot.send_message(call.message.chat.id, f"🎉 Ты купил скин - {item.get('name')}!")
    elif item_type == "box":
        item = daily.get("box", {})
        price = apply_discount(item.get("price", 0), discount + item.get("discount", 0))
        if p["coins"] < price:
            bot.answer_callback_query(call.id, f"❌ Нужно {price}💰", show_alert=True)
            return
        p["coins"] -= price
        add_box_to_inventory(uid, item.get("key", "обычный"))
        p["shop_xp"] = p.get("shop_xp", 0) + 50
        save_all()
        bot.answer_callback_query(call.id, f"✅ Куплен {item.get('name')}!")
        bot.send_message(call.message.chat.id, f"📦 {item.get('name')} добавлен в инвентарь!")
    elif item_type == "coins":
        item = daily.get("coins", {})
        price = apply_discount(item.get("price", 0), discount + item.get("discount", 0))
        if p["coins"] < price:
            bot.answer_callback_query(call.id, f"❌ Нужно {price}💰", show_alert=True)
            return
        p["coins"] -= price
        p["coins"] += item.get("amount", 0)
        p["shop_xp"] = p.get("shop_xp", 0) + 50
        save_all()
        bot.answer_callback_query(call.id, f"✅ Куплено {item.get('amount')} монет!")
        bot.send_message(call.message.chat.id, f"💰 Ты получил {item.get('amount')} монет!")

@bot.callback_query_handler(func=lambda call: call.data.startswith("shop_buy_season_"))
def shop_buy_season(call):
    uid = str(call.from_user.id)
    p = get_player(uid)
    index = int(call.data.replace("shop_buy_season_", ""))
    discount = get_shop_discount(p.get("shop_xp", 0)) + (20 if is_vip_active(uid) else 0)
    season = shop_offers.get("season", [])
    if index >= len(season):
        bot.answer_callback_query(call.id, "❌ Предложение не найдено!", show_alert=True)
        return
    offer = season[index]
    if offer["type"] == "brawler":
        price = apply_discount(offer.get("price", 0), discount + offer.get("discount", 0))
        if p["coins"] < price:
            bot.answer_callback_query(call.id, f"❌ Нужно {price}💰", show_alert=True)
            return
        if offer.get("name") in p["brawlers"]:
            bot.answer_callback_query(call.id, "❌ Уже есть!", show_alert=True)
            return
        p["coins"] -= price
        p["brawlers"].append(offer.get("name"))
        p["shop_xp"] = p.get("shop_xp", 0) + 50
        save_all()
        bot.answer_callback_query(call.id, f"✅ Куплен {offer.get('name')}!")
        bot.send_message(call.message.chat.id, f"🎉 Ты купил бойца - {offer.get('name')}!")
    else:
        price = apply_discount(offer.get("price", 0), discount + offer.get("discount", 0))
        if p["gems"] < price:
            bot.answer_callback_query(call.id, f"❌ Нужно {price}💎", show_alert=True)
            return
        if offer.get("name") in p.get("skins", []):
            bot.answer_callback_query(call.id, "❌ Уже есть!", show_alert=True)
            return
        if offer.get("brawler") not in p["brawlers"]:
            bot.answer_callback_query(call.id, f"❌ Нужен {offer.get('brawler')}!", show_alert=True)
            return
        p["gems"] -= price
        if "skins" not in p:
            p["skins"] = []
        p["skins"].append(offer.get("name"))
        p["shop_xp"] = p.get("shop_xp", 0) + 50
        save_all()
        bot.answer_callback_query(call.id, f"✅ Куплен {offer.get('name')}!")
        bot.send_message(call.message.chat.id, f"🎉 Ты купил скин - {offer.get('name')}!")

@bot.callback_query_handler(func=lambda call: call.data == "shop_buy_hot")
def shop_buy_hot(call):
    uid = str(call.from_user.id)
    p = get_player(uid)
    discount = get_shop_discount(p.get("shop_xp", 0)) + (20 if is_vip_active(uid) else 0)
    hot = shop_offers.get("hot", {})
    if not hot:
        bot.answer_callback_query(call.id, "❌ Нет горячего предложения!", show_alert=True)
        return
    if hot["type"] == "brawler":
        price = apply_discount(hot.get("price", 0), discount + hot.get("discount", 0))
        if p["coins"] < price:
            bot.answer_callback_query(call.id, f"❌ Нужно {price}💰", show_alert=True)
            return
        if hot.get("name") in p["brawlers"]:
            bot.answer_callback_query(call.id, "❌ Уже есть!", show_alert=True)
            return
        p["coins"] -= price
        p["brawlers"].append(hot.get("name"))
        p["shop_xp"] = p.get("shop_xp", 0) + 50
        save_all()
        bot.answer_callback_query(call.id, f"✅ Куплен {hot.get('name')}!")
        bot.send_message(call.message.chat.id, f"🎉 Ты купил бойца - {hot.get('name')}!")
    else:
        price = apply_discount(hot.get("price", 0), discount + hot.get("discount", 0))
        if p["gems"] < price:
            bot.answer_callback_query(call.id, f"❌ Нужно {price}💎", show_alert=True)
            return
        if hot.get("name") in p.get("skins", []):
            bot.answer_callback_query(call.id, "❌ Уже есть!", show_alert=True)
            return
        if hot.get("brawler") not in p["brawlers"]:
            bot.answer_callback_query(call.id, f"❌ Нужен {hot.get('brawler')}!", show_alert=True)
            return
        p["gems"] -= price
        if "skins" not in p:
            p["skins"] = []
        p["skins"].append(hot.get("name"))
        p["shop_xp"] = p.get("shop_xp", 0) + 50
        save_all()
        bot.answer_callback_query(call.id, f"✅ Куплен {hot.get('name')}!")
        bot.send_message(call.message.chat.id, f"🎉 Ты купил скин - {hot.get('name')}!")

@bot.callback_query_handler(func=lambda call: call.data.startswith("shop_buy_trophy_"))
def shop_buy_trophy(call):
    uid = str(call.from_user.id)
    p = get_player(uid)
    item_key = call.data.replace("shop_buy_trophy_", "")
    trophy_shop = shop_offers.get("trophy", generate_trophy_shop())
    item = None
    for i in trophy_shop:
        if i["key"] == item_key:
            item = i
            break
    if not item:
        bot.answer_callback_query(call.id, "❌ Товар не найден!", show_alert=True)
        return
    season_trophies = p.get("season_trophies", 0)
    if season_trophies < item["price"]:
        bot.answer_callback_query(call.id, f"❌ Нужно {item['price']}🏆", show_alert=True)
        return
    p["season_trophies"] -= item["price"]
    if item_key == "skin":
        available_skins = [s for s in ALL_SKINS if s["name"] not in p.get("skins", []) and s["brawler"] in p["brawlers"]]
        if available_skins:
            skin = random.choice(available_skins)
            if "skins" not in p:
                p["skins"] = []
            p["skins"].append(skin["name"])
            save_all()
            bot.answer_callback_query(call.id, f"✅ Куплен скин {skin['name']}!")
            bot.send_message(call.message.chat.id, f"🎉 Ты получил скин - {skin['name']}!")
        else:
            p["coins"] += 200
            save_all()
            bot.answer_callback_query(call.id, "✅ 200 монет (все скины уже есть)!")
            bot.send_message(call.message.chat.id, "💰 Ты получил 200 монет (все скины уже есть)!")
    else:
        add_box_to_inventory(uid, item_key)
        save_all()
        bot.answer_callback_query(call.id, f"✅ Куплен {item['name']}!")
        bot.send_message(call.message.chat.id, f"📦 {item['name']} добавлен в инвентарь!")

@bot.callback_query_handler(func=lambda call: call.data.startswith("shop_buy_premium_"))
def shop_buy_premium(call):
    uid = str(call.from_user.id)
    p = get_player(uid)
    item = call.data.replace("shop_buy_premium_", "")
    if item.startswith("skin_"):
        skin_name = item.replace("skin_", "")
        skin_data = next((s for s in ALL_SKINS if s["name"] == skin_name), None)
        if not skin_data:
            bot.answer_callback_query(call.id, "❌ Скин не найден!", show_alert=True)
            return
        if skin_name in p.get("skins", []):
            bot.answer_callback_query(call.id, "❌ Уже есть!", show_alert=True)
            return
        if p["gems"] < skin_data["price"]:
            bot.answer_callback_query(call.id, f"❌ Нужно {skin_data['price']}💎", show_alert=True)
            return
        p["gems"] -= skin_data["price"]
        if "skins" not in p:
            p["skins"] = []
        p["skins"].append(skin_name)
        save_all()
        bot.answer_callback_query(call.id, f"✅ Куплен {skin_name}!")
        bot.send_message(call.message.chat.id, f"🎉 Ты купил скин - {skin_name}!")
    elif item == "boost_trophies":
        if p["gems"] < 50:
            bot.answer_callback_query(call.id, "❌ Нужно 50💎", show_alert=True)
            return
        p["gems"] -= 50
        p["buffs"]["boost_trophies"] = datetime.datetime.now().timestamp() + 3600
        save_all()
        bot.answer_callback_query(call.id, "✅ Буст активирован на 1 час!")
        bot.send_message(call.message.chat.id, "⚡ Буст x2 кубки активирован на 1 час!")
    elif item == "boost_coins":
        if p["gems"] < 30:
            bot.answer_callback_query(call.id, "❌ Нужно 30💎", show_alert=True)
            return
        p["gems"] -= 30
        p["buffs"]["boost_coins"] = datetime.datetime.now().timestamp() + 3600
        save_all()
        bot.answer_callback_query(call.id, "✅ Буст активирован на 1 час!")
        bot.send_message(call.message.chat.id, "💰 Буст x2 монеты активирован на 1 час!")
    elif item == "boost_tokens":
        if p["gems"] < 40:
            bot.answer_callback_query(call.id, "❌ Нужно 40💎", show_alert=True)
            return
        p["gems"] -= 40
        p["buffs"]["boost_tokens"] = datetime.datetime.now().timestamp() + 3600
        save_all()
        bot.answer_callback_query(call.id, "✅ Буст активирован на 1 час!")
        bot.send_message(call.message.chat.id, "🎟️ Буст x2 жетоны БП активирован на 1 час!")

# ==================== МАГАЗИН СКИНОВ ====================
@bot.message_handler(func=lambda m: m.text == "👕 Магазин скинов" and m.chat.type == "private")
def shop_skins(m):
    uid = str(m.from_user.id)
    p = get_player(uid)
    text = "👕 МАГАЗИН СКИНОВ\n\n"
    markup = types.InlineKeyboardMarkup(row_width=2)
    for skin in ALL_SKINS:
        if skin["name"] not in p.get("skins", []):
            if skin["brawler"] in p["brawlers"]:
                text += f"{skin['emoji']} {skin['name']} - {skin['price']}💎\n"
                markup.add(types.InlineKeyboardButton(f"{skin['emoji']} Купить", callback_data=f"buy_skin_{skin['name']}"))
            else:
                text += f"🔒 {skin['emoji']} {skin['name']} (нужен {skin['brawler']}) - {skin['price']}💎\n"
        else:
            text += f"✅ {skin['emoji']} {skin['name']} (УЖЕ ЕСТЬ)\n"
    bot.send_message(m.chat.id, text, reply_markup=markup)

@bot.callback_query_handler(func=lambda call: call.data.startswith("buy_skin_"))
def buy_skin(call):
    uid = str(call.from_user.id)
    p = get_player(uid)
    skin_name = call.data.replace("buy_skin_", "")
    skin_data = next((s for s in ALL_SKINS if s["name"] == skin_name), None)
    if not skin_data:
        bot.answer_callback_query(call.id, "❌ Скин не найден!")
        return
    if skin_name in p.get("skins", []):
        bot.answer_callback_query(call.id, "❌ Уже есть!")
        return
    if p["gems"] < skin_data["price"]:
        bot.answer_callback_query(call.id, f"❌ Нужно {skin_data['price']}💎")
        return
    p["gems"] -= skin_data["price"]
    if "skins" not in p:
        p["skins"] = []
    p["skins"].append(skin_name)
    save_all()
    bot.answer_callback_query(call.id, f"✅ Куплен {skin_name}!")

# ==================== КЛУБЫ ====================
@bot.message_handler(func=lambda m: m.text == "🏢 Клубы" and m.chat.type == "private")
def club_menu(m):
    markup = types.ReplyKeyboardMarkup(resize_keyboard=True)
    markup.add("📋 Список клубов", "➕ Создать клуб", "🔍 Найти клуб")
    markup.add("📊 Мой клуб", "🚪 Выйти из клуба", "◀️ Назад")
    bot.send_message(m.chat.id, "🏢 Меню клубов:", reply_markup=markup)

@bot.message_handler(func=lambda m: m.text == "📋 Список клубов" and m.chat.type == "private")
def list_clubs(m):
    if not clubs:
        bot.send_message(m.chat.id, "❌ Клубов нет!")
        return
    text = "📋 КЛУБЫ:\n\n"
    for name, data in clubs.items():
        lvl = get_club_level(data)
        text += f"🏷️ {name} | Ур.{lvl} | {len(data['members'])} уч.\n"
    bot.send_message(m.chat.id, text)

@bot.message_handler(func=lambda m: m.text == "➕ Создать клуб" and m.chat.type == "private")
def create_club(m):
    p = get_player(m.from_user.id)
    if p.get("club"):
        bot.send_message(m.chat.id, "❌ Ты уже в клубе!")
        return
    bot.send_message(m.chat.id, "Введите название клуба:")
    bot.register_next_step_handler(m, process_club_create)

def process_club_create(m):
    name = m.text.strip()
    if name in clubs:
        bot.send_message(m.chat.id, "❌ Такое название уже есть!")
        return
    uid = str(m.from_user.id)
    p = get_player(uid)
    clubs[name] = {"owner": uid, "owner_name": p["name"], "members": [uid], "xp": 0}
    p["club"] = name
    save_all()
    bot.send_message(m.chat.id, f"✅ Клуб '{name}' создан!")

@bot.message_handler(func=lambda m: m.text == "🔍 Найти клуб" and m.chat.type == "private")
def find_club(m):
    bot.send_message(m.chat.id, "Введите название клуба:")
    bot.register_next_step_handler(m, process_find_club)

def process_find_club(m):
    name = m.text.strip()
    if name not in clubs:
        bot.send_message(m.chat.id, "❌ Клуб не найден!")
        return
    data = clubs[name]
    text = f"🏷️ {name}\n👑 Владелец: {data['owner_name']}\n👥 Участников: {len(data['members'])}"
    bot.send_message(m.chat.id, text)

@bot.message_handler(func=lambda m: m.text == "📊 Мой клуб" and m.chat.type == "private")
def my_club(m):
    p = get_player(m.from_user.id)
    if not p.get("club") or p["club"] not in clubs:
        bot.send_message(m.chat.id, "❌ Ты не в клубе!")
        return
    data = clubs[p["club"]]
    text = f"🏷️ {p['club']}\n👑 Владелец: {data['owner_name']}\n👥 Участников: {len(data['members'])}\n\nУчастники:\n"
    for mid in data["members"]:
        if mid in db:
            text += f"- {db[mid]['name']} ({db[mid]['trophies']}🏆)\n"
    bot.send_message(m.chat.id, text)

@bot.message_handler(func=lambda m: m.text == "🚪 Выйти из клуба" and m.chat.type == "private")
def leave_club(m):
    uid = str(m.from_user.id)
    p = get_player(uid)
    if not p.get("club"):
        bot.send_message(m.chat.id, "❌ Ты не в клубе!")
        return
    name = p["club"]
    if name in clubs:
        clubs[name]["members"].remove(uid)
        if not clubs[name]["members"]:
            del clubs[name]
    p["club"] = None
    save_all()
    bot.send_message(m.chat.id, "✅ Ты вышел из клуба!")
# ==================== ТОП ====================
@bot.message_handler(func=lambda m: m.text == "🏆 Топ" and m.chat.type == "private")
def top_menu(m):
    markup = types.InlineKeyboardMarkup(row_width=2)
    markup.add(
        types.InlineKeyboardButton("🏆 По кубкам", callback_data="top_trophies"),
        types.InlineKeyboardButton("💰 По монетам", callback_data="top_coins"),
        types.InlineKeyboardButton("🥊 По бойцам", callback_data="top_brawlers"),
        types.InlineKeyboardButton("🏅 По победам", callback_data="top_wins")
    )
    bot.send_message(m.chat.id, "🏆 ВЫБЕРИ КАТЕГОРИЮ:", reply_markup=markup)

@bot.callback_query_handler(func=lambda call: call.data.startswith("top_"))
def show_top(call):
    cat = call.data.replace("top_", "")
    players = []
    for uid, data in db.items():
        if cat == "trophies":
            score = data.get("trophies", 0)
        elif cat == "coins":
            score = data.get("coins", 0)
        elif cat == "brawlers":
            score = len(data.get("brawlers", []))
        elif cat == "wins":
            score = data.get("total_wins", 0)
        else:
            continue
        players.append((uid, data.get("name", "Unknown"), score))
    if not players:
        bot.answer_callback_query(call.id, "❌ Нет игроков!")
        return
    players.sort(key=lambda x: x[2], reverse=True)
    top = players[:10]
    names = {"trophies": "🏆 КУБКИ", "coins": "💰 МОНЕТЫ", "brawlers": "🥊 БОЙЦЫ", "wins": "🏅 ПОБЕДЫ"}
    text = f"🏆 ТОП ПО {names.get(cat, cat)}:\n\n"
    medals = ["🥇", "🥈", "🥉"]
    for i, (uid, name, score) in enumerate(top):
        medal = medals[i] if i < 3 else f"{i+1}."
        vip = "⭐ " if is_vip_active(uid) else ""
        text += f"{medal} {vip}{name} - {score}\n"
    bot.answer_callback_query(call.id)
    bot.send_message(call.message.chat.id, text)

# ==================== ДОСТИЖЕНИЯ ====================
@bot.message_handler(func=lambda m: m.text == "🏅 Достижения" and m.chat.type == "private")
def achievements_menu(m):
    uid = str(m.from_user.id)
    p = get_player(uid)
    unlocked = p.get("achievements", [])
    all_1_0 = [ach for ach in ACHIEVEMENTS.keys() if ach not in ["win_streak_5", "win_streak_10", "win_streak_20"]]
    has_all_1_0 = all(ach in unlocked for ach in all_1_0)
    text = "🏅 ДОСТИЖЕНИЯ\n\n📋 ОСНОВНЫЕ:\n"
    for aid, data in ACHIEVEMENTS.items():
        if aid in ["win_streak_5", "win_streak_10", "win_streak_20"]:
            continue
        status = "✅" if aid in unlocked else "⬜"
        text += f"{status} {data['name']}\n"
    if has_all_1_0:
        text += "\n🌟 ДОСТИЖЕНИЯ 2.0 (ОТКРЫТЫ):\n"
        for aid, data in ACHIEVEMENTS_2_0.items():
            status = "✅" if aid in unlocked else "⬜"
            text += f"{status} {data['name']}\n"
    else:
        text += f"\n🔒 Достижения 2.0 откроются когда получишь все основные!\n({len([a for a in all_1_0 if a in unlocked])}/{len(all_1_0)})"
    text += f"\n📊 {len(unlocked)}/{len(ACHIEVEMENTS) - 3 + len(ACHIEVEMENTS_2_0)}"
    bot.send_message(m.chat.id, text)
  # ==================== ПУТЬ К СЛАВЕ ====================
@bot.message_handler(func=lambda m: m.text == "📜 Путь к славе" and m.chat.type == "private")
def road(m):
    uid = str(m.from_user.id)
    p = get_player(uid)
    check_road_rewards(uid)
    rank = get_rank(p["trophies"])
    status = get_player_status(p["trophies"])
    selected = p.get("selected_brawler", "Шелли")
    brawler_trophies = p.get("brawler_trophies", {}).get(selected, 90)
    season_trophies = p.get("season_trophies", 0)
    text = f"📜 ПУТЬ К СЛАВЕ\n\n🏆 Кубки: {p['trophies']}/500000\n🥊 {selected}: {brawler_trophies} кубков\n{rank['emoji']} Ранг: {rank['name']}\n{status['emoji']} Статус: {status['name']}\n🎯 {get_next_rank_info(p['trophies'])}\n📊 Сезонных кубков: {season_trophies}\n\n🎁 НАГРАДЫ:\n"
    for trophy, reward in sorted(ROAD_REWARDS.items()):
        icon = "✅" if trophy <= p["trophies"] else "⬜"
        if reward["type"] == "coins":
            text += f"{icon} {trophy}🏆: {reward['amount']}💰\n"
        elif reward["type"] == "gems":
            text += f"{icon} {trophy}🏆: {reward['amount']}💎\n"
        elif reward["type"] == "brawler":
            text += f"{icon} {trophy}🏆: 🥊{reward['name']}\n"
    bot.send_message(m.chat.id, text)

# ==================== ЕЖЕДНЕВНЫЕ ЗАДАНИЯ ====================
@bot.message_handler(func=lambda m: m.text == "📋 Ежедневные задания" and m.chat.type == "private")
def daily_tasks_menu(m):
    uid = str(m.from_user.id)
    data = get_daily_tasks(uid)
    text = "📋 ЕЖЕДНЕВНЫЕ ЗАДАНИЯ:\n\n"
    for task in data["tasks"]:
        progress = data["progress"].get(task["id"], 0)
        claimed = task["id"] in data.get("claimed", [])
        status = "✅" if claimed else f"{progress}/{task['target']}"
        text += f"{task['name']}: {status}\n"
    bot.send_message(m.chat.id, text)

# ==================== ЕЖЕДНЕВНЫЕ БОНУСЫ ====================
@bot.message_handler(func=lambda m: m.text == "🎰 Ежедневные бонусы" and m.chat.type == "private")
def daily_bonus_menu(m):
    uid = str(m.from_user.id)
    p = get_player(uid)
    today = datetime.datetime.now().strftime("%Y-%m-%d")
    text = "🎰 ЕЖЕДНЕВНЫЕ БОНУСЫ\n\n"
    if p.get("last_daily") == today:
        text += "✅ Бонус дня уже получен!\n"
    else:
        text += "🎁 Бонус дня: нажми чтобы получить\n"
    last_wheel = p.get("last_wheel")
    if last_wheel:
        diff = (datetime.datetime.now() - datetime.datetime.strptime(last_wheel, "%Y-%m-%d %H:%M:%S")).total_seconds() / 3600
        if diff < 4:
            text += f"🎡 Колесо: через {int((4-diff)*60)} минут\n"
        else:
            text += "🎡 Колесо: доступно!\n"
    else:
        text += "🎡 Колесо: доступно!\n"
    if p.get("last_quiz_date") == today:
        text += "📝 Викторина: уже сегодня ✅\n"
    else:
        text += "📝 Викторина: доступна!\n"
    markup = types.InlineKeyboardMarkup(row_width=2)
    markup.add(
        types.InlineKeyboardButton("🎁 Бонус дня", callback_data="daily_claim"),
        types.InlineKeyboardButton("🎡 Колесо", callback_data="wheel_free"),
        types.InlineKeyboardButton("💎 Колесо (50💎)", callback_data="wheel_gems"),
        types.InlineKeyboardButton("📝 Викторина", callback_data="daily_quiz")
    )
    bot.send_message(m.chat.id, text, reply_markup=markup)

@bot.callback_query_handler(func=lambda call: call.data == "daily_claim")
def daily_claim(call):
    uid = str(call.from_user.id)
    p = get_player(uid)
    today = datetime.datetime.now().strftime("%Y-%m-%d")
    if p.get("last_daily") == today:
        bot.answer_callback_query(call.id, "❌ Уже получил сегодня!")
        return
    streak = p.get("login_streak", 0) + 1
    p["login_streak"] = streak
    if streak >= 7:
        reward = 500
        gems = 5
        p["gems"] += gems
        text = f"🎁 СУПЕР БОНУС! +{reward}💰 +{gems}💎 + супер-ящик!"
        add_box_to_inventory(uid, "омега")
    else:
        reward = streak * 10 + 40
        text = f"🎁 Бонус дня {streak}/7: +{reward}💰"
        if streak % 3 == 0:
            add_box_to_inventory(uid, "обычный")
            text += " + ящик"
    p["coins"] += reward
    p["last_daily"] = today
    save_all()
    bot.answer_callback_query(call.id, text)

@bot.callback_query_handler(func=lambda call: call.data == "wheel_free" or call.data == "wheel_gems")
def wheel_spin(call):
    uid = str(call.from_user.id)
    p = get_player(uid)
    if call.data == "wheel_free":
        last = p.get("last_wheel")
        if last:
            diff = (datetime.datetime.now() - datetime.datetime.strptime(last, "%Y-%m-%d %H:%M:%S")).total_seconds() / 3600
            if diff < 4:
                bot.answer_callback_query(call.id, f"⏳ {int((4-diff)*60)} мин")
                return
    else:
        if p["gems"] < 50:
            bot.answer_callback_query(call.id, "❌ Нужно 50💎")
            return
        p["gems"] -= 50
    reward = random.choices(WHEEL_REWARDS, weights=[r["chance"] for r in WHEEL_REWARDS])[0]
    if reward["type"] == "coins":
        p["coins"] += reward["amount"]
    elif reward["type"] == "gems":
        p["gems"] += reward["amount"]
    elif reward["type"] == "tokens":
        p["bp_tokens"] += reward["amount"]
    elif reward["type"] == "brawler":
        if reward["amount"] not in p["brawlers"]:
            p["brawlers"].append(reward["amount"])
    p["last_wheel"] = datetime.datetime.now().strftime("%Y-%m-%d %H:%M:%S")
    save_all()
    bot.answer_callback_query(call.id, f"🎉 {reward['emoji']} {reward['name']}!")

@bot.callback_query_handler(func=lambda call: call.data == "daily_quiz")
def daily_quiz(call):
    uid = str(call.from_user.id)
    today = datetime.datetime.now().strftime("%Y-%m-%d")
    if db[uid].get("last_quiz_date") == today:
        bot.answer_callback_query(call.id, "❌ Уже сегодня!")
        return
    qs = random.sample(QUIZ_QUESTIONS, 5)
    quiz_data[uid] = {"questions": qs, "current": 0, "score": 0}
    send_quiz_question(call.message.chat.id, uid)

def send_quiz_question(chat_id, uid):
    data = quiz_data.get(uid)
    if not data or data["current"] >= len(data["questions"]):
        finish_quiz(chat_id, uid)
        return
    q = data["questions"][data["current"]]
    text = f"📝 ВОПРОС {data['current'] + 1}/{len(data['questions'])}\n\n{q['question']}\n\n"
    markup = types.InlineKeyboardMarkup(row_width=2)
    for i, opt in enumerate(q["options"]):
        markup.add(types.InlineKeyboardButton(opt, callback_data=f"quiz_{uid}_{i}"))
    bot.send_message(chat_id, text, reply_markup=markup)

@bot.callback_query_handler(func=lambda call: call.data.startswith("quiz_"))
def quiz_answer(call):
    parts = call.data.split("_")
    uid = parts[1]
    ans = int(parts[2])
    data = quiz_data.get(uid)
    if not data:
        return
    q = data["questions"][data["current"]]
    if ans == q["correct"]:
        data["score"] += 1
        bot.answer_callback_query(call.id, "✅ Правильно! 🎉")
    else:
        correct = q["options"][q["correct"]]
        bot.answer_callback_query(call.id, f"❌ Неправильно! Ответ: {correct}")
    data["current"] += 1
    save_all()
    send_quiz_question(call.message.chat.id, uid)

def finish_quiz(chat_id, uid):
    data = quiz_data.pop(uid, {})
    p = get_player(uid)
    score = data.get("score", 0)
    if score >= 4:
        reward = 200
        text = "🌟 Отлично!"
    elif score >= 3:
        reward = 150
        text = "👍 Хорошо!"
    elif score >= 2:
        reward = 100
        text = "📚 Неплохо!"
    else:
        reward = 50
        text = "😅 Нужно больше практики!"
    p["coins"] += reward
    p["last_quiz_date"] = datetime.datetime.now().strftime("%Y-%m-%d")
    save_all()
    bot.send_message(chat_id, f"📝 ВИКТОРИНА ЗАВЕРШЕНА!\n\n{score}/5\n{text}\n🎁 +{reward}💰")

# ==================== ПРОФИЛЬ ====================
@bot.message_handler(func=lambda m: m.text == "👤 Мой профиль" and m.chat.type == "private")
def profile_menu(m):
    uid = str(m.from_user.id)
    p = get_player(uid)
    rank = get_rank(p["trophies"])
    status = get_player_status(p["trophies"])
    selected = p.get("selected_brawler", "Шелли")
    brawler_wins = p.get("brawler_wins", {}).get(selected, 0)
    brank = get_brawler_rank(brawler_wins)
    title = p.get("selected_title", "Нет титула")
    tier = get_tier(p["trophies"])
    tier_name = get_tier_name(tier)
    text = f"👤 МОЙ ПРОФИЛЬ\n\n📛 Имя: {p['name']}\n🆔 ID: {uid}\n🏷️ Титул: {title}\n🏆 Кубки: {p['trophies']}\n📊 Тир: {tier} ({tier_name})\n📊 Ранг: {rank['emoji']} {rank['name']}\n📛 Статус: {status['emoji']} {status['name']}\n🥊 Выбран: {selected} {brank['emoji']}\n🏆 Побед: {p['total_wins']}\n💔 Поражений: {p.get('total_losses', 0)}\n🔥 Винстрик: {p.get('win_streak', 0)} (макс: {p.get('max_win_streak', 0)})\n💰 Монет: {p['coins']}\n💎 Гемов: {p['gems']}\n💪 Очков силы: {p.get('power_points', 0)}\n📦 Открыто ящиков: {p.get('boxes_opened', 0)}\n⭐ VIP: {'✅ Да' if is_vip_active(uid) else '❌ Нет'}\n🏅 Достижений: {len(p.get('achievements', []))}\n⚔️ Дуэлей: {p.get('duel_wins', 0)} побед / {p.get('duel_losses', 0)} поражений\n👥 Друзей: {len(p.get('friends', []))}"
    bot.send_message(m.chat.id, text)

# ==================== МОИ БОЙЦЫ ====================
@bot.message_handler(func=lambda m: m.text == "🥊 Мои бойцы" and m.chat.type == "private")
def my_brawlers_menu(m):
    uid = str(m.from_user.id)
    p = get_player(uid)
    text = "🥊 МОИ БОЙЦЫ\n\n"
    markup = types.InlineKeyboardMarkup(row_width=3)
    for brawler in p["brawlers"]:
        wins = p.get("brawler_wins", {}).get(brawler, 0)
        rank = get_brawler_rank(wins)
        trophies = p.get("brawler_trophies", {}).get(brawler, 90)
        is_selected = "✅" if p.get("selected_brawler") == brawler else ""
        text += f"{is_selected} {rank['emoji']} {brawler}: {wins} побед, {trophies}🏆\n"
        markup.add(types.InlineKeyboardButton(f"{rank['emoji']} {brawler}", callback_data=f"select_{brawler}"))
    text += f"\n📊 Всего бойцов: {len(p['brawlers'])}/{len(ALL_BRAWLERS)}"
    bot.send_message(m.chat.id, text, reply_markup=markup)

@bot.callback_query_handler(func=lambda call: call.data.startswith("select_"))
def select_brawler(call):
    uid = str(call.from_user.id)
    brawler = call.data.replace("select_", "")
    p = get_player(uid)
    if brawler not in p["brawlers"]:
        bot.answer_callback_query(call.id, "❌ У тебя нет этого бойца!")
        return
    p["selected_brawler"] = brawler
    save_all()
    bot.answer_callback_query(call.id, f"✅ Выбран {brawler}!")
    bot.send_message(call.message.chat.id, f"🥊 Теперь ты играешь за {brawler}!")

# ==================== VIP ====================
@bot.message_handler(func=lambda m: m.text == "⭐ VIP" and m.chat.type == "private")
def vip_menu(m):
    uid = str(m.from_user.id)
    if is_vip_active(uid):
        p = get_player(uid)
        text = f"⭐ VIP АКТИВЕН!\nТип: {p.get('vip_type', 'VIP')}\nДо: {p.get('vip_until', 'Неизвестно')}"
    else:
        text = "⭐ VIP\n\n💰 Цены:\n50⭐ - 30 дней\n150⭐ - 90 дней\nNFT - 365 дней\n\n📤 Отправь звёзды на @sak4ratatar105"
    bot.send_message(m.chat.id, text)

# ==================== ИВЕНТ ====================
@bot.message_handler(func=lambda m: m.text == "🎯 Ивент" and m.chat.type == "private")
def event_menu(m):
    if not event_data.get("active", False):
        bot.send_message(m.chat.id, "❌ Нет активного ивента!")
        return
    uid = str(m.from_user.id)
    p = get_player(uid)
    progress = event_data.get("progress", 0)
    goal = event_data.get("goal", 0)
    name = event_data.get("name", "Ивент")
    percent = int(progress / goal * 100) if goal > 0 else 0
    bar = "▓" * (percent // 5) + "░" * (20 - percent // 5)
    text = f"🎯 {name}\n\nПрогресс: {progress} / {goal}\n[{bar}] {percent}%\n\nТвои победы: {p.get('event_wins', 0)}"
    bot.send_message(m.chat.id, text)

# ==================== ЯЩИКИ ====================
@bot.message_handler(func=lambda m: m.text == "📦 Ящики" and m.chat.type == "private")
def boxes_menu(m):
    uid = str(m.from_user.id)
    p = get_player(uid)
    boxes = p.get("boxes", {})
    text = "📦 ТВОИ ЯЩИКИ\n\n"
    has = False
    for box in ALL_BOXES:
        count = boxes.get(box["key"], 0)
        if count > 0:
            has = True
        text += f"{box['emoji']} {box['name']}: {count} шт.\n"
    if not has:
        text += "\n❌ У тебя пока нет ящиков!"
        bot.send_message(m.chat.id, text)
        return
    text += "\nВыбери ящик:"
    markup = types.InlineKeyboardMarkup(row_width=2)
    for box in ALL_BOXES:
        if boxes.get(box["key"], 0) > 0:
            markup.add(types.InlineKeyboardButton(f"{box['emoji']} {box['name']}", callback_data=f"open_{box['key']}"))
    bot.send_message(m.chat.id, text, reply_markup=markup)

@bot.callback_query_handler(func=lambda call: call.data.startswith("open_"))
def open_box_callback(call):
    uid = str(call.from_user.id)
    box_key = call.data.replace("open_", "")
    rewards, error = open_box(uid, box_key)
    if error:
        bot.answer_callback_query(call.id, error, show_alert=True)
        return
    bot.answer_callback_query(call.id, "🎁 Ящик открыт!")
    bot.send_message(call.message.chat.id, "📦 Ты получил:\n" + "\n".join(rewards))
    boxes_menu(call.message)

# ==================== ДРУГИЕ ФИЧИ (СНИК ПИКИ + ПРОМОКОДЫ) ====================
@bot.message_handler(func=lambda m: m.text == "📰 Другие фичи" and m.chat.type == "private")
def other_features(m):
    markup = types.InlineKeyboardMarkup(row_width=2)
    markup.add(
        types.InlineKeyboardButton("📰 Сник пики", callback_data="sneak_menu"),
        types.InlineKeyboardButton("🎫 Промокоды", callback_data="promo_menu")
    )
    bot.send_message(m.chat.id, "📰 ДРУГИЕ ФИЧИ\n\nВыбери раздел:", reply_markup=markup)

@bot.callback_query_handler(func=lambda call: call.data == "sneak_menu")
def sneak_menu_callback(call):
    uid = call.from_user.id
    if uid not in ALLOWED_USERS:
        bot.answer_callback_query(call.id, "❌ Нет доступа!", show_alert=True)
        return
    sneak_menu(call.message)

@bot.callback_query_handler(func=lambda call: call.data == "promo_menu")
def promo_menu_callback(call):
    text = "🎫 ПРОМОКОДЫ\n\nВведи промокод вручную:\n/promo [код]\n\n📋 ДОСТУПНЫЕ ПРОМОКОДЫ:\n"
    for code in promo_codes.keys():
        text += f"▪️ {code}\n"
    markup = types.InlineKeyboardMarkup()
    markup.add(types.InlineKeyboardButton("🎁 Активировать HEROES", callback_data="promo_heroes"))
    bot.send_message(call.message.chat.id, text, reply_markup=markup)

@bot.callback_query_handler(func=lambda call: call.data == "promo_heroes")
def promo_heroes(call):
    uid = str(call.from_user.id)
    p = get_player(uid)
    if p.get("promo_heroes_used", False):
        bot.answer_callback_query(call.id, "❌ Ты уже активировал этот промокод!", show_alert=True)
        return
    p["promo_heroes_used"] = True
    p["gems"] += 50
    p["coins"] += 105
    add_box_to_inventory(uid, "баффи")
    save_all()
    bot.answer_callback_query(call.id, "🎁 Промокод HEROES активирован!")
    bot.send_message(call.message.chat.id, "🎁 ПРОМОКОД HEROES АКТИВИРОВАН!\n\n✅ +50💎\n✅ +105💰\n✅ +1 Ящик Баффи")

@bot.message_handler(commands=['promo'])
def promo_command(m):
    try:
        code = m.text.split()[1].upper()
        if code == "HEROES":
            uid = str(m.from_user.id)
            p = get_player(uid)
            if p.get("promo_heroes_used", False):
                bot.reply_to(m, "❌ Ты уже активировал Heroes!")
                return
            p["promo_heroes_used"] = True
            p["gems"] += 50
            p["coins"] += 105
            add_box_to_inventory(uid, "баффи")
            save_all()
            bot.reply_to(m, "🎁 Промокод HEROES активирован!\n+50💎 +105💰 + Ящик Баффи")
            return
        if code in promo_codes:
            uid = str(m.from_user.id)
            p = get_player(uid)
            p["coins"] += promo_codes[code]
            save_all()
            bot.reply_to(m, f"✅ Промокод активирован! +{promo_codes[code]}💰")
        else:
            bot.reply_to(m, "❌ Неверный промокод!")
    except:
        bot.reply_to(m, "❌ /promo [код]")

# ==================== ДУЭЛИ ====================
@bot.message_handler(commands=['duel'])
def duel_start(m):
    try:
        parts = m.text.split()
        enemy_id = parts[1]
        bet = int(parts[2])
        uid = str(m.from_user.id)
        if uid == enemy_id:
            bot.reply_to(m, "❌ Нельзя вызвать себя!")
            return
        if enemy_id not in db:
            bot.reply_to(m, "❌ Игрок не найден!")
            return
        if bet < 10:
            bot.reply_to(m, "❌ Минимальная ставка: 10 монет!")
            return
        p = get_player(uid)
        if p["coins"] < bet:
            bot.reply_to(m, f"❌ У тебя нет {bet} монет!")
            return
        duel_requests[uid] = {"enemy": enemy_id, "bet": bet}
        bot.send_message(int(enemy_id), f"⚔️ Игрок {p['name']} вызывает тебя на дуэль!\n💰 Ставка: {bet} монет\n\n/accept {uid}")
        bot.reply_to(m, f"✅ Вызов отправлен {db[enemy_id]['name']}!")
    except:
        bot.reply_to(m, "❌ /duel [ID] [ставка]")

@bot.message_handler(commands=['accept'])
def duel_accept(m):
    try:
        enemy_id = m.text.split()[1]
        uid = str(m.from_user.id)
        if enemy_id not in duel_requests:
            bot.reply_to(m, "❌ Нет активных вызовов!")
            return
        data = duel_requests[enemy_id]
        if data["enemy"] != uid:
            bot.reply_to(m, "❌ Это не для тебя!")
            return
        p1 = get_player(enemy_id)
        p2 = get_player(uid)
        bet = data["bet"]
        if p1["coins"] < bet:
            bot.send_message(m.chat.id, "❌ У соперника нет монет!")
            return
        if p2["coins"] < bet:
            bot.reply_to(m, "❌ У тебя нет монет!")
            return
        p1_power = len(p1["brawlers"]) + p1["total_wins"] // 10
        p2_power = len(p2["brawlers"]) + p2["total_wins"] // 10
        total = p1_power + p2_power
        if random.random() < p1_power / total:
            winner = p1
            loser = p2
            winner_id = enemy_id
            loser_id = uid
        else:
            winner = p2
            loser = p1
            winner_id = uid
            loser_id = enemy_id
        winner["coins"] += bet
        loser["coins"] -= bet
        winner["duel_wins"] = winner.get("duel_wins", 0) + 1
        loser["duel_losses"] = loser.get("duel_losses", 0) + 1
        save_all()
        bot.send_message(m.chat.id, f"⚔️ ДУЭЛЬ ЗАВЕРШЕНА!\n\nПобедитель: {winner['name']} 🎉\nПроигравший: {loser['name']} 💔\n💰 Ставка: {bet} монет перешла к {winner['name']}!")
        bot.send_message(int(winner_id), f"🎉 Ты победил в дуэли! +{bet}💰")
        bot.send_message(int(loser_id), f"💔 Ты проиграл в дуэли! -{bet}💰")
        del duel_requests[enemy_id]
    except:
        bot.reply_to(m, "❌ /accept [ID]")

# ==================== АДМИНКА ====================
@bot.message_handler(func=lambda m: m.text == "⚙️ Админка" and m.from_user.id == ADMIN_ID and m.chat.type == "private")
def admin_panel(m):
    markup = types.InlineKeyboardMarkup(row_width=2)
    markup.add(
        types.InlineKeyboardButton("👥 Игроки", callback_data="admin_players"),
        types.InlineKeyboardButton("💰 Экономика", callback_data="admin_economy"),
        types.InlineKeyboardButton("📢 Новости", callback_data="admin_news"),
        types.InlineKeyboardButton("🏅 VIP", callback_data="admin_vip"),
        types.InlineKeyboardButton("🎁 Промокоды", callback_data="admin_promo"),
        types.InlineKeyboardButton("🛒 Магазин", callback_data="admin_shop"),
        types.InlineKeyboardButton("🎯 Ивенты", callback_data="admin_events"),
        types.InlineKeyboardButton("📊 Статистика", callback_data="admin_stats"),
        types.InlineKeyboardButton("⚙️ Настройки", callback_data="admin_settings"),
        types.InlineKeyboardButton("🛠 Логи", callback_data="admin_logs")
    )
    total_players = len(db)
    total_clubs = len(clubs)
    total_coins = sum(p.get("coins", 0) for p in db.values())
    total_gems = sum(p.get("gems", 0) for p in db.values())
    vip_active = sum(1 for uid in db if is_vip_active(uid))
    total_wins = sum(p.get("total_wins", 0) for p in db.values())
    text = f"⚙️ АДМИН-ПАНЕЛЬ\n\n📊 СТАТИСТИКА:\n👥 Игроков: {total_players}\n🏢 Клубов: {total_clubs}\n🏆 Всего побед: {total_wins}\n💰 Монет: {total_coins}\n💎 Гемов: {total_gems}\n⭐ VIP: {vip_active}\n\nВыбери раздел:"
    bot.send_message(m.chat.id, text, reply_markup=markup)

# ==================== СБРОС КУБКОВ ====================
def reset_trophies():
    for uid, data in db.items():
        trophies = data.get("trophies", 90)
        if trophies > 1000:
            data["trophies"] = 1000
            if "brawler_trophies" in data:
                for brawler in data["brawler_trophies"]:
                    if data["brawler_trophies"][brawler] > 1000:
                        data["brawler_trophies"][brawler] = 1000
    save_all()
    try:
        bot.send_message(ADMIN_ID, "🔄 КУБКИ СБРОШЕНЫ ДО 1000!")
    except:
        pass
    for uid in db.keys():
        try:
            bot.send_message(int(uid), "🔄 СЕЗОН ЗАКОНЧИЛСЯ!\nТвои кубки сброшены до 1000.")
        except:
            pass

def check_season_reset():
    season_file = "season_reset.txt"
    today = datetime.datetime.now().strftime("%Y-%m-%d")
    if not os.path.exists(season_file):
        with open(season_file, "w") as f:
            f.write(today)
        reset_trophies()
    else:
        with open(season_file, "r") as f:
            last_reset = f.read().strip()
        try:
            last_date = datetime.datetime.strptime(last_reset, "%Y-%m-%d")
            if (datetime.datetime.now() - last_date).days >= 14:
                with open(season_file, "w") as f:
                    f.write(today)
                reset_trophies()
        except:
            with open(season_file, "w") as f:
                f.write(today)
            reset_trophies()

# ==================== НАЗАД ====================
@bot.message_handler(func=lambda m: m.text == "◀️ Назад" and m.chat.type == "private")
def back_to_main(m):
    start(m)

# ==================== ЗАПУСК ====================
if __name__ == '__main__':
    load_all()
    check_season_reset()
    threading.Thread(target=lambda: app.run(host="0.0.0.0", port=10000), daemon=True).start()
    bot.polling(none_stop=True)
