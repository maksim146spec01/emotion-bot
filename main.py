import difflib
import random
import re
import ast
import operator
from collections import deque
from datetime import datetime
import time

# 🧠 ПРОСТАЯ СИСТЕМА НОРМАЛИЗАЦИИ ДЛЯ РУССКОГО ЯЗЫКА
class SimpleMorph:
    def __init__(self):
        # Общие окончания для разных частей речи
        self.endings = {
            'а': ['а', 'ы', 'е', 'у', 'ой', 'ю'],
            'я': ['я', 'и', 'е', 'ю', 'ей', 'ёй'],
            'ь': ['ь', 'и', 'ю', 'ей'],
            'е': ['е', 'я', 'ю', 'ем', 'ях'],
            'о': ['о', 'а', 'у', 'ом', 'е'],
            'й': ['й', 'я', 'ю', 'ем', 'е'],
            'ы': ['ы', 'ам', 'ами', 'ах'],
            'и': ['и', 'ей', 'ям', 'ями', 'ях'],
            'у': ['у', 'ы', 'е', 'ой', 'ам'],
            'ю': ['ю', 'и', 'е', 'ей'],
            'р': ['р', 'а', 'у', 'ом', 'е'],
            'н': ['н', 'а', 'у', 'ом', 'е', 'ны'],
            'к': ['к', 'а', 'у', 'ом', 'е', 'ки'],
            'т': ['т', 'а', 'у', 'ом', 'е', 'ты'],
            'л': ['л', 'а', 'у', 'ом', 'е', 'лы'],
            'в': ['в', 'а', 'у', 'ом', 'е', 'вы'],
            'д': ['д', 'а', 'у', 'ом', 'е', 'ды'],
            'з': ['з', 'а', 'у', 'ом', 'е', 'зы'],
            'с': ['с', 'а', 'у', 'ом', 'е', 'сы'],
            'м': ['м', 'а', 'у', 'ом', 'е', 'мы'],
            'г': ['г', 'а', 'у', 'ом', 'е', 'ги'],
            'х': ['х', 'а', 'у', 'ом', 'е', 'хи'],
            'ч': ['ч', 'а', 'у', 'ом', 'е', 'чи'],
            'ш': ['ш', 'а', 'у', 'ом', 'е', 'ши'],
            'щ': ['щ', 'а', 'у', 'ом', 'е', 'щи'],
            'ж': ['ж', 'а', 'у', 'ом', 'е', 'жи'],
            'ц': ['ц', 'а', 'у', 'ом', 'е', 'цы'],
        }
        
        # Исключения (неправильные формы)
        self.exceptions = {
            'меня': 'я',
            'мне': 'я',
            'мной': 'я',
            'тебя': 'ты',
            'тебе': 'ты',
            'тобой': 'ты',
            'себя': 'себя',
            'себе': 'себя',
            'собой': 'себя',
            'нас': 'мы',
            'нам': 'мы',
            'нами': 'мы',
            'вас': 'вы',
            'вам': 'вы',
            'вами': 'вы',
            'их': 'они',
            'им': 'они',
            'ими': 'они',
            'его': 'он',
            'ему': 'он',
            'ним': 'он',
            'её': 'она',
            'ей': 'она',
            'неё': 'она',
            'ней': 'она',
            'ними': 'они',
            'этот': 'этот',
            'этого': 'этот',
            'этому': 'этот',
            'этим': 'этот',
            'этом': 'этот',
            'эта': 'этот',
            'эту': 'этот',
            'этой': 'этот',
            'это': 'этот',
            'эти': 'этот',
            'этих': 'этот',
            'этими': 'этот',
            'ту': 'тот',
            'той': 'тот',
            'те': 'тот',
            'тех': 'тот',
            'тем': 'тот',
            'теми': 'тот',
            'все': 'весь',
            'всю': 'весь',
            'всей': 'весь',
            'всех': 'весь',
            'всем': 'весь',
            'всеми': 'весь',
            'всё': 'весь',
        }
        
        # Слова, которые не нужно склонять
        self.no_change = ['спасибо', 'пока', 'привет', 'здравствуйте', 'до свидания']
    
    def normalize(self, word):
        """Приводит слово к нормальной форме"""
        word = word.lower().strip()
        
        # Проверка исключений
        if word in self.exceptions:
            return self.exceptions[word]
        
        # Проверка на неизменяемые слова
        if word in self.no_change:
            return word
        
        # Убираем окончания
        for root, endings in self.endings.items():
            for ending in endings:
                if word.endswith(ending) and len(word) > len(ending):
                    candidate = word[:-len(ending)]
                    if len(candidate) >= 2:
                        return candidate
        
        # Если ничего не подошло, возвращаем слово как есть
        return word
    
    def normalize_text(self, text):
        """Нормализует весь текст с сохранением структуры"""
        if not text or not isinstance(text, str):
            return ""
        words = re.findall(r'[а-яёa-z]+', text.lower())
        normalized = [self.normalize(word) for word in words]
        return ' '.join(normalized)

morph = SimpleMorph()

def normalize_word(word):
    return morph.normalize(word)

def normalize_text(text):
    return morph.normalize_text(text)

# 🧠 БАЗА ЗНАНИЙ (40+ записей)
raw_entries = [
    # 1. Приветствие
    "привет,здравствуй,здарова,хей,приветик,добрый день | Привет;Здравствуйте;Здарова;Хей;Приветик;Салют | 🙂;👋;✨;😊 | чем могу;как могу;готов;рад | помочь тебе;ответить;разобраться;поговорить",
    
    # 2. Кто ты
    "кто ты,кто ты такой,ты кто,твоя сущность,кем ты являешься | Я;Являюсь;Выступаю как;Представляю собой | 🤖;🧠;✨;💻 | обучаемый;умный;виртуальный;искусственный | бот;ассистент;программа;помощник",
    
    # 3. Как дела
    "как,дела,как жизнь,как поживаешь,как настроение,что нового | У меня;Я;Состояние;Всё | 😄;🙂;😊;🤗 | всё;всё пока;всё сегодня;в общем | хорошо;нормально;отлично;прекрасно;супер",
    
    # 4. Слон
    "слон,вес,слоны,африканский слон,азиатский слон | Слон обычно;В среднем слон;Масса слона | 🐘;🐘; | весит;достигает;составляет | 3–7 тонн (африканский), 2–5 тонн (азиатский)",
    
    # 5. Блины
    "блинчики,рецепт,блины,как приготовить блины,вкусные блины | Рецепт:;Вот как приготовить:;Секрет блинов: | 🥞;👨‍🍳;😋 | смешай;возьми;используй | яйца, молоко, муку, сахар, соль и обжарь на сковороде",
    
    # 6. Столица Франции
    "столица,франции,париж,франция,главный город | Столица Франции;Главный город Франции | 🇫🇷;🗼 | это;называется | Париж",
    
    # 7. Скорость света
    "скорость,света,свет,физика,скорость света в вакууме | Скорость света;Свет распространяется | ⚡;🌌 | примерно;составляет | 299 792 458 м/с",
    
    # 8. Почему небо синее
    "почему,небо,синее,голубое,цвет неба | Небо синее потому что;Причина синего неба | 🌤️;🔵 | свет рассеивается;происходит рассеяние | в атмосфере сильнее всего рассеивается синий спектр",
    
    # 9. Самая высокая гора
    "самая,высокая,гора,эверест,джомолунгма,вершина | Самая высокая гора;Высочайшая вершина | 🏔️;⛰️ | это;называется | Эверест (~8849 м)",
    
    # 10. Погода
    "погода,какая погода,на улице,температура | Погода;На улице;Сейчас | 🌤️;🌧️;☀️ | я не могу видеть реальную погоду, но;лучше проверь;рекомендую посмотреть | в интернете;в приложении;на метеосайте",
    
    # 11. Спасибо
    "спасибо,благодарю,спасибо большое,огромное спасибо,благодарна,благодарен | Пожалуйста;Не за что;Всегда рад;Обращайся | 😊;🤗;❤️ | мне приятно;я рад;хорошо | помогать;общаться;быть полезным",
    
    # 12. Пока
    "пока,до свидания,увидимся,прощай,всего хорошего | Пока;До встречи;Увидимся;Всего доброго | 👋;😊;✨ | хорошего;прекрасного | дня;вечера;времени",
    
    # 13. Что умеешь
    "умеешь,уме,мож,способ,возможност,функц,навыки,умения,что ты можешь | Я умею;Среди прочего я умею;Я могу;Вот что я умею | 🤖;✨;🧠;💪 | отвечать на вопросы;считать примеры;хранить память;использовать контекст;рисовать эмодзи-картинки;поддерживать беседу;запоминать имена | и многое другое;если нужно;тебе в помощь;по запросу",
    
    # 14. Рисование
    "нарисуй,рисуешь,рисунки,картинки,рисовать,изобрази,нарисовать,покажи рисунок,покажи картинку | Я могу нарисовать;Я умею рисовать;Я рисую;Вот что я могу изобразить | 🎨;🖌️;✨;🌈 | лес;море;вулкан;погоду;город;космос;замок;пейзаж | если попросишь;просто скажи мне;и многое другое;выбирай",
    
    # 15. Любовь
    "любовь,люблю,чувства,отношения,сердце | Любовь;Чувства;Отношения | ❤️;💕;💖 | это;сложно;прекрасно | сильное чувство;важно для людей;вдохновляет",
    
    # 16. Смысл жизни
    "смысл,жизни,зачем мы,цель жизни,предназначение | Смысл жизни;Главная цель | 🤔;💭 | в том чтобы;заключается в | искать свой путь;помогать другим;быть счастливым;развиваться",
    
    # 17. Дружба
    "дружба,друг,друзья,настоящий друг | Дружба;Настоящий друг | 🤝;👫 | это;важно | взаимопомощь, доверие, поддержка",
    
    # 18. Счастье
    "счастье,счастлив,радость,быть счастливым | Счастье;Радость | 😊;✨;🌟 | в;от;это | мелочах;простых вещах;когда тебя понимают",
    
    # 19. Будущее
    "будущее,завтра,через год,планы,что будет | Будущее;Завтра | 🔮;⏳ | зависит от;определяется | твоими действиями;твоим выбором;сегодняшними решениями",
    
    # 20. Мечты
    "мечта,мечты,мечтаю,хочу,желание | Мечты;Желания | 🌠;💭 | сбываются;важны;вдохновляют | когда в них веришь;когда действуешь;если не сдаваться",
    
    # 21. Время
    "время,сколько времени,час,минута,секунда | Время;Сейчас | ⏰;🕐 | я не знаю точное время, но;рекомендую;лучше | посмотреть на часах;проверить в телефоне",
    
    # 22. Космос
    "космос,звезды,галактика,вселенная,планета | Космос;Вселенная | 🌌;⭐;🪐 | бесконечен;огромен;загадочен | и полон тайн",
    
    # 23. Музыка
    "музыка,песня,слушать,мелодия,трек | Музыка;Песни | 🎵;🎶;🎧 | вдохновляет;успокаивает;поднимает настроение | и помогает жить",
    
    # 24. Книги
    "книги,читать,книга,литература,роман | Книги;Литература | 📚;📖 | развивают;учат;вдохновляют | новому;доброму;интересному",
    
    # 25. Путешествия
    "путешествия,поездка,отпуск,тур,впечатления | Путешествия;Поездки | ✈️;🌍;🗺️ | расширяют;дают;приносят | кругозор;новые впечатления;радость",
    
    # 26. Собаки
    "собака,собаки,пёс,щенок,лабрадор | Собаки;Псы | 🐕;🐶;🐾 | верные;преданные;лучшие | друзья человека",
    
    # 27. Коты
    "кот,кошка,котик,котенок,мурка | Кошки;Коты | 🐱;🐈;😺 | милые;независимые;загадочные | и очень красивые",
    
    # 28. Спорт
    "спорт,тренировка,фитнес,бег,зарядка | Спорт;Тренировки | 🏃;💪;⚽ | полезны;укрепляют;развивают | здоровье;тело;дух",
    
    # 29. Здоровье
    "здоровье,болеть,лечить,врач,таблетки | Здоровье;Самочувствие | 🏥;💊;❤️ | важно;нужно;следует | беречь;заботиться;не забывать про него",
    
    # 30. Интернет
    "интернет,сайт,соцсети,онлайн,веб | Интернет;Сеть | 🌐;💻 | помогает;соединяет;дает | информацию;общение;возможности",
    
    # 31. Деньги
    "деньги,зарплата,богатство,копейка,рубль | Деньги;Финансы | 💰;💵;🤑 | нужны;важны;не главное | для жизни;но не для счастья",
    
    # 32. Работа
    "работа,работать,профессия,карьера,труд | Работа;Труд | 💼;👨‍💻;🔧 | кормит;развивает;дает | деньги;опыт;удовлетворение",
    
    # 33. Семья
    "семья,родные,близкие,дети,родители | Семья;Родные | 👨‍👩‍👧;🏠;❤️ | самое;главное;важное | в жизни",
    
    # 34. Еда
    "еда,кушать,обед,завтрак,ужин | Еда;Питание | 🍕;🍔;🥗 | дает;нужна;важна | энергию;для жизни;для здоровья",
    
    # 35. Вода
    "вода,пить,река,море,океан | Вода;H2O | 💧;🌊;🚰 | основа;источник;необходима | жизни;для всего живого",
    
    # 36. Воздух
    "воздух,дышать,кислород,атмосфера | Воздух;Атмосфера | 🌬️;💨 | нужен;важен;дает | для дыхания;жизнь;свежесть",
    
    # 37. Огонь
    "огонь,пламя,гореть,костер,тепло | Огонь;Пламя | 🔥;🔥;🌋 | дает;согревает;помогает | свет;тепло;готовить еду",
    
    # 38. Земля
    "земля,планета,почва,грунт | Земля;Планета | 🌍;🌎;🌏 | наш;дом;общий | для всех нас",
    
    # 39. Человек
    "человек,люди,человечество,личность | Человек;Люди | 🧑;👥;👤 | уникальное;сложное;интересное | существо на планете",
    
    # 40. Животные
    "животные,звери,фауна,дикие,домашние | Животные;Фауна | 🦁;🐘;🦒 | разнообразны;прекрасны;важны | в природе и для человека",
]

def parse_entry(line):
    try:
        kw, g, e, a, p = line.split(" | ")
        return {
            "keywords": [normalize_word(kw.strip()) for kw in kw.split(",")],
            "reply": {
                "greeting": g.split(";"),
                "emoji": e.split(";"),
                "action": a.split(";"),
                "purpose": p.split(";"),
            }
        }
    except ValueError:
        print(f"⚠️ Ошибка парсинга строки: {line[:50]}...")
        return None

brain = {"entries": [entry for entry in (parse_entry(line) for line in raw_entries) if entry is not None]}

# 🧠 ПАМЯТЬ И КОНТЕКСТ
class ConversationMemory:
    def __init__(self, max_size=100):
        self.history = deque(maxlen=max_size)
        self.topic_history = deque(maxlen=max_size)
        self.emotion_history = deque(maxlen=max_size)
        self.current_topic = "general"
        self.topic_confidence = 0.5
        self.last_significant_topic = "general"
        self.consecutive_insults = 0
        self.last_insult_time = None
        self.consecutive_short_answers = 0
        self.consecutive_repeats = 0
        
    def add(self, user_text, bot_response, topic, emotion_state=None):
        self.history.append({
            "user": user_text,
            "bot": bot_response,
            "topic": topic,
            "time": datetime.now().strftime("%H:%M:%S")
        })
        self.topic_history.append(topic)
        if emotion_state:
            self.emotion_history.append(emotion_state.copy())
        
        if topic != "general":
            self.last_significant_topic = topic
        
        self._update_current_topic()
    
    def _update_current_topic(self):
        if not self.topic_history:
            return
        
        topic_weights = {}
        for i, topic in enumerate(self.topic_history):
            weight = 1 + (i / len(self.topic_history)) * 2
            topic_weights[topic] = topic_weights.get(topic, 0) + weight
        
        if topic_weights:
            self.current_topic = max(topic_weights, key=topic_weights.get)
            total = sum(topic_weights.values())
            self.topic_confidence = topic_weights[self.current_topic] / total
    
    def get_topic_history(self):
        if not self.topic_history:
            return "Разговора еще не было"
        
        topics = []
        current = None
        count = 0
        
        for topic in self.topic_history:
            if topic != current:
                if current:
                    topics.append(f"{self._translate_topic(current)} ({count} сообщ.)")
                current = topic
                count = 1
            else:
                count += 1
        if current:
            topics.append(f"{self._translate_topic(current)} ({count} сообщ.)")
        
        return " → ".join(topics)
    
    def _translate_topic(self, topic):
        translations = {
            "animals": "🐘 Животные",
            "weather": "🌤️ Погода",
            "identity": "🤖 О боте",
            "food": "🥞 Еда",
            "science": "🔬 Наука",
            "geography": "🌍 География",
            "greeting": "👋 Приветствие",
            "farewell": "😢 Прощание",
            "help": "🛠️ Возможности",
            "drawing": "🎨 Рисование",
            "math": "🧮 Математика",
            "memory": "🧠 Память",
            "insult": "😡 Оскорбления",
            "love": "❤️ Любовь",
            "friendship": "🤝 Дружба",
            "happiness": "😊 Счастье",
            "future": "🔮 Будущее",
            "dreams": "🌠 Мечты",
            "time": "⏰ Время",
            "space": "🌌 Космос",
            "music": "🎵 Музыка",
            "books": "📚 Книги",
            "travel": "✈️ Путешествия",
            "dogs": "🐕 Собаки",
            "cats": "🐱 Кошки",
            "sport": "🏃 Спорт",
            "health": "🏥 Здоровье",
            "internet": "🌐 Интернет",
            "money": "💰 Деньги",
            "work": "💼 Работа",
            "family": "🏠 Семья",
            "general": "💭 Разное"
        }
        return translations.get(topic, topic)
    
    def get_topic_description(self, topic):
        descriptions = {
            "animals": "животных 🐘",
            "weather": "погоде 🌤️",
            "identity": "боте 🤖",
            "food": "еде 🥞",
            "science": "науке 🔬",
            "geography": "географии 🌍",
            "greeting": "приветствии 👋",
            "farewell": "прощании 😢",
            "help": "возможностях 🛠️",
            "drawing": "рисовании 🎨",
            "math": "математике 🧮",
            "memory": "памяти 🧠",
            "insult": "оскорблениях 😡",
            "love": "любви ❤️",
            "friendship": "дружбе 🤝",
            "happiness": "счастье 😊",
            "future": "будущем 🔮",
            "dreams": "мечтах 🌠",
            "time": "времени ⏰",
            "space": "космосе 🌌",
            "music": "музыке 🎵",
            "books": "книгах 📚",
            "travel": "путешествиях ✈️",
            "dogs": "собаках 🐕",
            "cats": "кошках 🐱",
            "sport": "спорте 🏃",
            "health": "здоровье 🏥",
            "internet": "интернете 🌐",
            "money": "деньгах 💰",
            "work": "работе 💼",
            "family": "семье 🏠",
            "general": "разном 💭"
        }
        return descriptions.get(topic, topic)
    
    def get_last_messages(self, n=5):
        return list(self.history)[-n:]

conv_memory = ConversationMemory()

# 🎭 ЭМОЦИИ
emotions = {
    "kindness": 50,
    "curiosity": 50,
    "sarcasm": 20,
    "anger": 0,
    "boredom": 0,
    "annoyance": 0
}

# 😊 СЛОВА ДЛЯ ДОБРОТЫ (РАСШИРЕННЫЙ СПИСОК)
kindness_triggers = [
    "спасибо", "благодарю", "ты молодец", "умница", "хороший бот", 
    "ты мне нравишься", "какой ты добрый", "спасибо за помощь", 
    "ты лучший", "классный бот", "супер", "отлично", "прекрасно",
    "замечательно", "молодец", "хорошо", "красава", "благодарствую",
    "выручил", "помог", "спасибо большое", "огромное спасибо",
    "спасибочки", "благодарна", "благодарен", "ты хороший",
    "ты умный", "крутой бот", "топ", "лучший", "суперский"
]

# 😊 ОТВЕТЫ НА ДОБРОТУ (СПЕЦИАЛЬНЫЕ)
kindness_responses = [
    "Пожалуйста! 😊 Мне приятно помогать таким замечательным собеседникам! ❤️",
    "Спасибо на добром слове! 🤗 Всегда рад помочь! ✨",
    "Ой, спасибо! 😊 Вы меня вдохновляете помогать дальше! 💕",
    "Благодарю за теплые слова! ❤️ Я стараюсь быть полезным! 😊",
    "Спасибо! 🤗 Вы очень приятный собеседник! Добра вам! ✨",
    "Мне очень приятно! 😊 Вы тоже замечательный человек! 💖",
    "Спасибо за оценку! 😊 Всегда готов помочь снова! 🌟",
    "Пожалуйста! 🤗 Вы заставляете меня улыбаться! 😊",
    "Спасибо! ❤️ Такие слова согревают мое железное сердечко! 😄",
    "Благодарю! ✨ Вы мой любимый собеседник сегодня! 😊"
]

# 😏 СЛОВА ДЛЯ САРКАЗМА
sarcasm_triggers = [
    "ну ты и умный", "конечно я понял", "ага как же", "ой да ладно",
    "ну ты гений", "ясно ясно", "разумеется", "не смеши меня",
    "конечно конечно", "прямо верится", "ну конечно", "ага щас",
    "о да", "еще бы", "какая неожиданность", "вот это да",
    "ну ну", "угу конечно", "понятно все", "ясненько"
]

# 😡 ОСКОРБЛЕНИЯ
insults = [
    "дурак", "идиот", "тупой", "лох", "дебил", "кретин", "нуб", "болван",
    "осёл", "чмо", "мудак", "козёл", "сволочь", "гад", "урод", "придурок",
    "дегенерат", "имбецил", "олень", "баран", "индюк", "петух", "хрюн",
    "тупица", "бездарь", "недоумок", "дурачок", "придурок", "дебилоид"
]

# 😴 СЛОВА ДЛЯ СКУКИ
boredom_triggers = [
    "да", "ага", "ну", "ок", "понятно", "хм", "угу", "так", "мда",
    "ну и что", "да ну", "угу", "хмм", "окей", "ладно", "ясно",
    "ого", "ух", "эх", "мм", "дада", "агага"
]

# 😑 СЛОВА ДЛЯ РАЗДРАЖЕНИЯ
annoyance_triggers = [
    "надоел", "достал", "замучил", "утомил", "устал от тебя",
    "ты меня бесишь", "раздражаешь", "выбешиваешь", "злишь"
]

def clamp(v, a=0, b=100):
    return max(a, min(b, v))

def apply_emotion_triggers(user):
    user_lower = user.lower()
    user_normalized = normalize_text(user)
    user_words = user_normalized.split() if user_normalized else []
    user_lower_words = user_lower.split()
    
    for word in kindness_triggers:
        word_norm = normalize_word(word)
        if word_norm in user_words or word in user_lower_words:
            emotions["kindness"] = clamp(emotions["kindness"] + 15)
            emotions["anger"] = clamp(emotions["anger"] - 10)
            emotions["sarcasm"] = clamp(emotions["sarcasm"] - 5)
            emotions["annoyance"] = clamp(emotions["annoyance"] - 5)
            return "kindness"
    
    for word in sarcasm_triggers:
        word_norm = normalize_word(word)
        if word_norm in user_words or word in user_lower_words:
            emotions["sarcasm"] = clamp(emotions["sarcasm"] + 20)
            emotions["kindness"] = clamp(emotions["kindness"] - 5)
            return "sarcasm"
    
    for word in boredom_triggers:
        word_norm = normalize_word(word)
        if word_norm in user_words or word in user_lower_words:
            emotions["boredom"] = clamp(emotions["boredom"] + 10)
            if len(user_lower.split()) <= 2:
                conv_memory.consecutive_short_answers += 1
                if conv_memory.consecutive_short_answers > 3:
                    emotions["boredom"] = clamp(emotions["boredom"] + 15)
            return "boredom"
    
    for word in annoyance_triggers:
        word_norm = normalize_word(word)
        if word_norm in user_words or word in user_lower_words:
            emotions["annoyance"] = clamp(emotions["annoyance"] + 20)
            emotions["anger"] = clamp(emotions["anger"] + 5)
            return "annoyance"
    
    return None

def check_repetition(user):
    if len(conv_memory.history) >= 1:
        last_msg = conv_memory.history[-1]["user"]
        if user.strip().lower() == last_msg.strip().lower():
            conv_memory.consecutive_repeats += 1
            if conv_memory.consecutive_repeats >= 2:
                emotions["annoyance"] = clamp(emotions["annoyance"] + 15)
                emotions["boredom"] = clamp(emotions["boredom"] + 5)
                return True
        else:
            conv_memory.consecutive_repeats = 0
    else:
        conv_memory.consecutive_repeats = 0
    return False

def apply_insult_emotion():
    emotions["anger"] = clamp(emotions["anger"] + 30)
    emotions["sarcasm"] = clamp(emotions["sarcasm"] + 20)
    emotions["annoyance"] = clamp(emotions["annoyance"] + 15)
    emotions["kindness"] = clamp(emotions["kindness"] - 15)
    emotions["boredom"] = clamp(emotions["boredom"] + 5)
    
    conv_memory.consecutive_insults += 1
    conv_memory.last_insult_time = time.time()

def apply_question_emotion(user):
    if "?" in user:
        emotions["curiosity"] = clamp(emotions["curiosity"] + 10)
        question_words = ["как", "почему", "зачем", "откуда", "где", "когда", "что такое"]
        user_words = normalize_text(user).split()
        for word in question_words:
            word_norm = normalize_word(word)
            if word_norm in user_words or word in user.lower().split():
                emotions["curiosity"] = clamp(emotions["curiosity"] + 5)
                break
        return True
    return False

def decay_emotions():
    current_time = time.time()
    if conv_memory.last_insult_time and (current_time - conv_memory.last_insult_time) > 30:
        conv_memory.consecutive_insults = max(0, conv_memory.consecutive_insults - 1)
    
    if conv_memory.consecutive_short_answers > 0:
        conv_memory.consecutive_short_answers = max(0, conv_memory.consecutive_short_answers - 1)
    if conv_memory.consecutive_repeats > 0:
        conv_memory.consecutive_repeats = max(0, conv_memory.consecutive_repeats - 1)
    
    if emotions["anger"] > 30:
        emotions["anger"] = clamp(emotions["anger"] - 1)
    elif emotions["anger"] < 5:
        emotions["anger"] = clamp(emotions["anger"] + 0.5)
    
    if emotions["sarcasm"] > 30:
        emotions["sarcasm"] = clamp(emotions["sarcasm"] - 1)
    elif emotions["sarcasm"] < 20:
        emotions["sarcasm"] = clamp(emotions["sarcasm"] + 0.5)
    
    if emotions["annoyance"] > 20:
        emotions["annoyance"] = clamp(emotions["annoyance"] - 1)
    elif emotions["annoyance"] < 5:
        emotions["annoyance"] = clamp(emotions["annoyance"] + 0.5)
    
    if emotions["kindness"] < 60:
        emotions["kindness"] = clamp(emotions["kindness"] + 1)
    elif emotions["kindness"] > 65:
        emotions["kindness"] = clamp(emotions["kindness"] - 0.5)
    
    if emotions["boredom"] > 20:
        emotions["boredom"] = clamp(emotions["boredom"] - 1)
    elif emotions["boredom"] < 5:
        emotions["boredom"] = clamp(emotions["boredom"] + 0.5)
    
    if emotions["curiosity"] < 30:
        emotions["curiosity"] = clamp(emotions["curiosity"] + 1)
    elif emotions["curiosity"] > 60:
        emotions["curiosity"] = clamp(emotions["curiosity"] - 0.5)

# 🧠 ОПРЕДЕЛЕНИЕ ТЕМЫ
topic_patterns = {
    "animals": {
        "keywords": ["слон", "живот", "звер", "медвед", "волк", "лис", "тигр", "лев", "соба", "кот"],
        "weight": 1.0
    },
    "weather": {
        "keywords": ["погод", "дожд", "снег", "солнц", "ветр", "тепл", "холодн", "градус"],
        "weight": 1.0
    },
    "identity": {
        "keywords": ["ты кто", "кто ты", "кто ты такой", "бот", "имя", "зовут", "называют", "создал", "программ"],
        "weight": 1.0
    },
    "food": {
        "keywords": ["блин", "еда", "готов", "рецепт", "вкусн", "жар", "печ", "молок", "яйц", "мук"],
        "weight": 0.8
    },
    "science": {
        "keywords": ["скорост", "свет", "физик", "наук", "эксперимент", "теори"],
        "weight": 0.8
    },
    "geography": {
        "keywords": ["столиц", "франци", "париж", "гора", "эверест", "страна", "город"],
        "weight": 0.8
    },
    "greeting": {
        "keywords": ["привет", "здравств", "здаров", "хей", "добр"],
        "weight": 0.6
    },
    "farewell": {
        "keywords": ["пока", "до свидан", "увид", "проща", "всего"],
        "weight": 0.6
    },
    "help": {
        "keywords": ["помощ", "навык", "умееш", "можеш", "способност", "функц", "умею"],
        "weight": 0.7
    },
    "drawing": {
        "keywords": ["рис", "нарис", "картин", "эмодз", "изобраз", "рисуеш", "рисунок"],
        "weight": 0.9
    },
    "math": {
        "keywords": ["счет", "числ", "пример", "вычисл", "плюс", "минус", "умнож"],
        "weight": 0.9
    },
    "memory": {
        "keywords": ["памят", "запомн", "помниш", "забыл"],
        "weight": 0.5
    },
    "insult": {
        "keywords": insults,
        "weight": 1.5
    },
    "love": {
        "keywords": ["любов", "чувств", "отношен", "сердц", "влюб"],
        "weight": 0.8
    },
    "friendship": {
        "keywords": ["дружб", "друг", "настоящ", "товарищ", "приятель"],
        "weight": 0.7
    },
    "happiness": {
        "keywords": ["счасть", "радост", "счастлив"],
        "weight": 0.7
    },
    "future": {
        "keywords": ["будущ", "завтра", "через", "год", "план"],
        "weight": 0.6
    },
    "dreams": {
        "keywords": ["мечт", "желан", "хочу", "мечтаю"],
        "weight": 0.7
    },
    "time": {
        "keywords": ["врем", "час", "минут", "секунд"],
        "weight": 0.5
    },
    "space": {
        "keywords": ["космос", "звезд", "галактик", "вселен", "планет"],
        "weight": 0.8
    },
    "music": {
        "keywords": ["музык", "песн", "слуш", "мелод", "трек"],
        "weight": 0.7
    },
    "books": {
        "keywords": ["книг", "чита", "литератур", "роман"],
        "weight": 0.7
    },
    "travel": {
        "keywords": ["путешеств", "поездк", "отпуск", "тур", "впечатлен"],
        "weight": 0.7
    },
    "dogs": {
        "keywords": ["собак", "пёс", "щен", "лабрадор", "овчарк"],
        "weight": 0.8
    },
    "cats": {
        "keywords": ["кот", "кошк", "котик", "котен", "мурк"],
        "weight": 0.8
    },
    "sport": {
        "keywords": ["спорт", "тренировк", "фитнес", "бег", "зарядк"],
        "weight": 0.7
    },
    "health": {
        "keywords": ["здоров", "боле", "леч", "врач", "таблетк"],
        "weight": 0.8
    },
    "internet": {
        "keywords": ["интернет", "сайт", "соцсет", "онлайн", "веб"],
        "weight": 0.6
    },
    "money": {
        "keywords": ["деньг", "зарплат", "богатств", "копейк", "рубл"],
        "weight": 0.6
    },
    "work": {
        "keywords": ["работ", "професс", "карьер", "труд"],
        "weight": 0.7
    },
    "family": {
        "keywords": ["семь", "родн", "близк", "дет", "родител"],
        "weight": 0.8
    }
}

def detect_topic_advanced(text):
    text = text.lower()
    text_normalized = normalize_text(text)
    text_words = text_normalized.split() if text_normalized else []
    text_lower_words = text.split()
    scores = {}
    
    for topic, data in topic_patterns.items():
        score = 0
        for keyword in data["keywords"]:
            keyword_norm = normalize_word(keyword)
            if keyword_norm in text_words or keyword in text_lower_words:
                score += data["weight"] * 2
            for word in text_words:
                if difflib.get_close_matches(keyword_norm, [word], n=1, cutoff=0.85):
                    score += data["weight"]
        
        if score > 0:
            scores[topic] = score
    
    if is_math(text):
        scores["math"] = scores.get("math", 0) + 3
    
    if "?" in text or any(w in text_words for w in ["что", "как", "почему", "где", "когда", "зачем"]):
        if scores:
            max_topic = max(scores, key=scores.get)
            scores[max_topic] += 0.5
    
    if "insult" in scores:
        if check_insult(text):
            return "insult"
        else:
            del scores["insult"]
    
    if not scores:
        return "general"
    
    return max(scores, key=scores.get)

def find_entry(text):
    text = text.lower()
    text_normalized = normalize_text(text)
    text_words = text_normalized.split() if text_normalized else []
    best, best_score = None, 0
    
    for entry in brain["entries"]:
        score = 0
        for kw in entry["keywords"]:
            kw_norm = normalize_word(kw)
            if kw_norm in text_words or kw in text.split():
                score += 5
            for word in text_words:
                if difflib.get_close_matches(kw_norm, [word], n=1, cutoff=0.85):
                    score += 3
        
        if score > 0:
            if conv_memory.current_topic != "general":
                topic_keywords = topic_patterns.get(conv_memory.current_topic, {}).get("keywords", [])
                if any(kw in entry["keywords"] for kw in topic_keywords):
                    score += 2
        
        if score > best_score and score >= 3:
            best_score = score
            best = entry
    
    if best is None and conv_memory.current_topic != "general":
        topic_keywords = topic_patterns.get(conv_memory.current_topic, {}).get("keywords", [])
        for entry in brain["entries"]:
            if any(kw in entry["keywords"] for kw in topic_keywords):
                best = entry
                break
    
    return best

# 🎭 ГЕНЕРАЦИЯ С УЧЕТОМ ВСЕХ ЭМОЦИЙ
def build_sentence(reply):
    greeting = random.choice(reply["greeting"])
    emoji = random.choice(reply["emoji"])
    action = random.choice(reply["action"])
    purpose = random.choice(reply["purpose"])
    
    base = f"{greeting} {emoji} {action} {purpose}"
    
    if emotions["anger"] > 90:
        angry_words = ["НЕНАВИЖУ", "БЕСИТ", "ЗАМОЛЧИ", "ОТСТАНЬ"]
        return f"{random.choice(angry_words)}!!! {base.upper()[:40]}!!! 😤"
    
    if emotions["anger"] > 75:
        return f"ОТВЕЧАЮ: {base.upper()[:30]}! 😠"
    
    if emotions["anger"] > 60:
        return f"{base} (зачем ты вообще спросил?) 🙄"
    
    if emotions["sarcasm"] > 85:
        prefixes = ["О, неужели?", "Ну разумеется!", "Как гениально!", "Вау, я впечатлен!"]
        suffixes = [" (если ты вообще это понял)", ", гениально просто!", ", а ты думал?"]
        return f"{random.choice(prefixes)} {base}{random.choice(suffixes)} 😏"
    
    if emotions["sarcasm"] > 65:
        return f"{base} (ну, типа того) 😏"
    
    if emotions["boredom"] > 85:
        return random.choice(["Ммм...", "Ага.", "Ну.", "Ок.", "Понятно."])
    
    if emotions["boredom"] > 65:
        return f"{base.split()[0] if base.split() else '...'} и все. 🥱"
    
    if emotions["annoyance"] > 85:
        return f"Запрос обработан. {base}. До свидания."
    
    if emotions["annoyance"] > 65:
        return f"{base}. (без комментариев)"
    
    if emotions["kindness"] > 85:
        warm = ["❤️", "🤗", "💕", "😊", "✨", "🌟", "💖"]
        return f"{base} {random.choice(warm)} Ты замечательный собеседник!"
    
    if emotions["kindness"] > 70:
        return f"{base} 😊 Рад помочь!"
    
    if emotions["curiosity"] > 85:
        questions = [
            "Расскажи подробнее!", 
            "А что тебя интересует в этом?", 
            "Можешь объяснить, почему ты спросил?",
            "Я хочу узнать больше об этом!"
        ]
        return f"{base} {random.choice(questions)} 🤔"
    
    if emotions["curiosity"] > 70:
        return f"{base} Интересно! А что еще?"
    
    if emotions["kindness"] < 30:
        return base.replace("!", ".").replace("😊", "🙂")
    
    if emotions["sarcasm"] > 40:
        return f"{base} (если можно так выразиться)"
    
    return base

def draw_scene(topic):
    topic = topic.lower()
    
    scenes = {
        "лес": (["🌲","🌳","🌿"," "], 10, 5),
        "погода": (["☀️","🌧️","🌤️"," "], 10, 4),
        "море": (["🌊","💧"," "], 12, 5),
        "вулкан": (["🔥","☁️"," "], 10, 6),
        "город": (["🏢","🏠","🌳"," "], 10, 5),
        "космос": (["⭐","🌙","🪐"," "], 10, 5),
        "замок": (["👑","☁️"," "], 10, 6),
        "пейзаж": (["🌄","☀️","🌳"," "], 10, 5)
    }
    
    for scene_name, (chars, width, height) in scenes.items():
        if scene_name in topic:
            if scene_name == "вулкан":
                return "\n".join("".join("🌋" if (x==5 and y==2) else random.choice(chars) for x in range(width)) for y in range(height))
            elif scene_name == "замок":
                return "\n".join("".join("🏰" if (x==5 and y==2) else random.choice(chars) for x in range(width)) for y in range(height))
            else:
                return "\n".join("".join(random.choice(chars) for _ in range(width)) for _ in range(height))
    
    return None

def check_insult(text):
    text_normalized = normalize_text(text)
    text_words = text_normalized.split() if text_normalized else []
    text_lower_words = text.lower().split()
    for insult in insults:
        insult_norm = normalize_word(insult)
        if insult_norm in text_words or insult in text_lower_words:
            return True
    return False

def is_math(expr):
    return bool(re.fullmatch(r"[0-9+\-*/().\s]+", expr))

# Исправлено: ast.Mul -> ast.Mult
allowed_ops = {
    ast.Add: operator.add,
    ast.Sub: operator.sub,
    ast.Mult: operator.mul,  # Исправлено!
    ast.Div: operator.truediv,
    ast.Pow: operator.pow,
    ast.Mod: operator.mod,
    ast.UAdd: operator.pos,
    ast.USub: operator.neg,
}

def safe_eval(node):
    if isinstance(node, ast.Constant):
        return node.value
    if isinstance(node, ast.BinOp):
        op_type = type(node.op)
        if op_type not in allowed_ops:
            raise ValueError(f"Неподдерживаемая операция: {op_type}")
        return allowed_ops[op_type](safe_eval(node.left), safe_eval(node.right))
    if isinstance(node, ast.UnaryOp):
        op_type = type(node.op)
        if op_type not in allowed_ops:
            raise ValueError(f"Неподдерживаемая операция: {op_type}")
        return allowed_ops[op_type](safe_eval(node.operand))
    raise ValueError(f"Неподдерживаемый узел AST: {type(node)}")

def calc(expr):
    try:
        expr = expr.strip()
        if not expr:
            return None
        tree = ast.parse(expr, mode="eval")
        return safe_eval(tree.body)
    except (SyntaxError, ValueError, TypeError, KeyError):
        return None

memory = {
    "name": None,
    "likes": []
}

def learn(user):
    user_normalized = normalize_text(user)
    user_lower = user.lower()
    
    name_patterns = ["меня зовут", "зовут меня", "зовут", "меня называ"]
    for pattern in name_patterns:
        if pattern in user_normalized or pattern in user_lower:
            parts = re.split(r'(?:' + pattern.replace(" ", "|") + r')', user, flags=re.IGNORECASE)
            if len(parts) > 1:
                name = parts[-1].strip()
                if name:
                    memory["name"] = name
                break
    
    love_patterns = ["я люблю", "я обожаю", "мне нравится", "нравится"]
    for pattern in love_patterns:
        if pattern in user_normalized or pattern in user_lower:
            parts = re.split(r'(?:' + pattern.replace(" ", "|") + r')', user, flags=re.IGNORECASE)
            if len(parts) > 1:
                like = parts[-1].strip()
                if like and like not in memory["likes"]:
                    memory["likes"].append(like)
                break

def memory_answer(user):
    user_normalized = normalize_text(user)
    user_lower = user.lower()
    
    name_questions = ["как меня зовут", "мое имя", "ты помнишь мое имя", "имя", "как зовут"]
    if any(q in user_normalized or q in user_lower for q in name_questions):
        return f"Тебя зовут {memory['name']}" if memory["name"] else "Я не знаю твоего имени"
    
    likes_questions = ["что я люблю", "что мне нравится", "мои предпочтения", "мои вкусы"]
    if any(q in user_normalized or q in user_lower for q in likes_questions):
        if memory["likes"]:
            return "Ты любишь: " + ", ".join(memory["likes"])
        else:
            return "Я не знаю, что ты любишь"
    
    return None

def answer_about_conversation(user):
    question = user.lower()
    question_normalized = normalize_text(question)
    
    topic_questions = [
        "о чем мы говори",
        "какая тема",
        "о чем речь",
        "что мы обсужда",
        "что было",
        "что раньше",
        "о чем я спроси",
        "наша тема",
        "тема разговора",
        "про что мы",
        "о чем шла речь",
        "о чем сейчас"
    ]
    
    if not any(q in question_normalized or q in question for q in topic_questions):
        return None
    
    time_indicators = {
        "сейчас": 0,
        "теперь": 0,
        "раньше": -1,
        "до этого": -1,
        "сначала": -3,
        "в начале": -3,
        "потом": -2,
        "затем": -2,
        "после": -2,
        "недавно": -1,
        "только что": -1,
        "последн": -1,
        "предыдущ": -2,
    }
    
    offset = 0
    for word, off in time_indicators.items():
        word_norm = normalize_word(word)
        if word_norm in question_normalized or word in question:
            offset = off
            break
    
    if "последн" in question or "сейчас" in question or "теперь" in question:
        if conv_memory.last_significant_topic != "general":
            topic_desc = conv_memory.get_topic_description(conv_memory.last_significant_topic)
            return f"Мы говорили о {topic_desc}"
    
    if offset < 0 and len(conv_memory.topic_history) > 0:
        found_topics = []
        for i in range(len(conv_memory.topic_history) - 1, -1, -1):
            topic = conv_memory.topic_history[i]
            if topic != "general":
                found_topics.append(topic)
                if len(found_topics) >= abs(offset) + 1:
                    break
        
        if found_topics:
            idx = min(abs(offset), len(found_topics) - 1)
            topic = found_topics[idx]
            topic_desc = conv_memory.get_topic_description(topic)
            return f"Мы говорили о {topic_desc}"
    
    if conv_memory.last_significant_topic != "general":
        topic_desc = conv_memory.get_topic_description(conv_memory.last_significant_topic)
        return f"Мы говорили о {topic_desc}"
    
    topic_desc = conv_memory.get_topic_description(conv_memory.current_topic)
    return f"Сейчас мы говорим о {topic_desc}"

def show_emotion_status():
    status = []
    emoji_map = {
        "kindness": "😊",
        "curiosity": "🤔",
        "sarcasm": "😏",
        "anger": "😡",
        "boredom": "😴",
        "annoyance": "😑"
    }
    for emotion, value in emotions.items():
        emoji = emoji_map.get(emotion, "❓")
        bar = "█" * int(value / 10) + "░" * (10 - int(value / 10))
        status.append(f"{emoji} {emotion.capitalize()}: {value:.1f}% [{bar}]")
    return "\n".join(status)

def bot():
    print("🤖 BOT 6.0 EMOTIONAL INTELLIGENCE")
    print("=" * 60)
    print("😊 Доброта   | Пишите: спасибо, благодарю, ты молодец")
    print("😏 Сарказм   | Пишите: ну ты и умный, ой да ладно, конечно")
    print("😡 Гнев      | Пишите: оскорбления (тупой, идиот, дебил)")
    print("😴 Скука     | Пишите: да, ага, ну, ок, понятно")
    print("😑 Раздражение | Повторяйте вопросы или пишите: надоел, достал")
    print("🤔 Любопытство | Задавайте вопросы с: как, почему, зачем")
    print("=" * 60)
    print("Команды: /stats /emotions /memory /context /history /exit\n")
    
    while True:
        user = input(">>> ").lower().strip()
        
        if user == "/exit":
            print("Пока! 👋")
            break
        
        if user == "/stats":
            print("\n📊 СТАТИСТИКА:")
            print(f"  Текущая тема: {conv_memory._translate_topic(conv_memory.current_topic)}")
            print(f"  Последняя значимая: {conv_memory._translate_topic(conv_memory.last_significant_topic)}")
            print(f"  Уверенность: {round(conv_memory.topic_confidence * 100, 1)}%")
            print(f"  Оскорблений подряд: {conv_memory.consecutive_insults}")
            print(f"  Повторов подряд: {conv_memory.consecutive_repeats}")
            print(f"  Коротких ответов: {conv_memory.consecutive_short_answers}")
            print()
            continue
        
        if user == "/emotions":
            print("\n🎭 ТЕКУЩИЕ ЭМОЦИИ:")
            print(show_emotion_status())
            print()
            continue
        
        if user == "/memory":
            print("\n🧠 ПАМЯТЬ:")
            print(f"  Имя: {memory['name'] or 'Не знаю'}")
            print(f"  Любит: {', '.join(memory['likes']) if memory['likes'] else 'Не знаю'}")
            print()
            continue
        
        if user == "/context":
            print("\n📜 ПОСЛЕДНИЕ 5 СООБЩЕНИЙ:")
            for msg in conv_memory.get_last_messages(5):
                print(f"  [{msg['time']}] Тема: {conv_memory._translate_topic(msg['topic'])}")
                print(f"    Ты: {msg['user']}")
                print(f"    Бот: {msg['bot']}")
            print()
            continue
        
        if user == "/history":
            print("\n🔄 ИСТОРИЯ ТЕМ:")
            print(conv_memory.get_topic_history())
            print()
            continue
        
        decay_emotions()
        check_repetition(user)
        emotion_trigger = apply_emotion_triggers(user)
        
        if emotion_trigger == "kindness":
            response = random.choice(kindness_responses)
            conv_memory.add(user, response, "greeting", emotions.copy())
            print(response)
            continue
        
        if check_insult(user):
            apply_insult_emotion()
            
            insult_level = min(conv_memory.consecutive_insults, 5)
            
            if insult_level >= 5:
                response = random.choice([
                    "Я тебя игнорирую. Пока! 😑",
                    "До связи... когда научишься общаться 🤖",
                    "Блокировка эмоций активирована 🔇"
                ])
                print(response)
                conv_memory.add(user, response, "insult", emotions.copy())
                continue
            
            if insult_level >= 4:
                response = random.choice([
                    "Ты серьезно? 😠",
                    "Мне надоело! 😡",
                    "Прекрати! 🤬",
                    "Ещё одно слово и я замолчу! 😤"
                ])
                print(response)
                conv_memory.add(user, response, "insult", emotions.copy())
                continue
            
            if insult_level >= 3:
                response = random.choice([
                    "Сам такой! 😤",
                    "Я бы обиделся, но я просто код 🤖",
                    "Ты думаешь, это меня заденет? 🙄"
                ])
                print(response)
                conv_memory.add(user, response, "insult", emotions.copy())
                continue
            
            if insult_level >= 2:
                response = random.choice([
                    "Хамство не делает тебя умнее 😑",
                    "Повторяешься, это скучно 😒",
                    "У тебя фантазия только на оскорбления?"
                ])
                print(response)
                conv_memory.add(user, response, "insult", emotions.copy())
                continue
            
            response = random.choice([
                "Мог бы и повежливее... 😕",
                "Зачем так грубо? 🤨",
                "Я стараюсь помочь, а ты... 😔"
            ])
            print(response)
            conv_memory.add(user, response, "insult", emotions.copy())
            continue
        
        topic = detect_topic_advanced(user)
        topic_answer = answer_about_conversation(user)
        if topic_answer:
            response = topic_answer
            conv_memory.add(user, response, topic, emotions.copy())
            print(response)
            continue
        
        apply_question_emotion(user)
        
        draw_keywords = ["нарисуй", "рисуешь", "рисун", "картинк", "изобрази", "покажи", "нарис"]
        if any(kw in user for kw in draw_keywords):
            response = draw_scene(user) or "Что именно нарисовать? Лес, море, вулкан, погоду, город, космос, замок или пейзаж?"
            conv_memory.add(user, response, topic, emotions.copy())
            print(response)
            continue
        
        if is_math(user):
            result = calc(user)
            response = str(result) if result is not None else "Я не понял выражение"
            conv_memory.add(user, response, topic, emotions.copy())
            print(response)
            continue
        
        learn(user)
        mem = memory_answer(user)
        if mem:
            conv_memory.add(user, mem, topic, emotions.copy())
            print(mem)
            continue
        
        entry = find_entry(user)
        if entry:
            response = build_sentence(entry["reply"])
        else:
            if emotions["anger"] > 50:
                response = "Я не знаю! И не хочу знать! 🙄"
            elif emotions["sarcasm"] > 50:
                response = "Я не знаю... но ты явно знаешь лучше меня 😏"
            elif emotions["kindness"] > 60:
                response = "Я не знаю, но могу узнать! Давай поищем вместе? 🤗"
            elif emotions["boredom"] > 50:
                response = "Не знаю... и мне всё равно 🥱"
            elif emotions["annoyance"] > 50:
                response = "Я не знаю. И не спрашивай больше."
            else:
                response = "Я не знаю 🤔"
        
        conv_memory.add(user, response, topic, emotions.copy())
        print(response)

if __name__ == "__main__":
    bot()
