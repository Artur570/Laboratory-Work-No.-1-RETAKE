import csv
import re
import json
from collections import Counter

INPUT = "01_internet_magazin.csv"
OUTPUT = "clean_messages.csv"

STOP_WORDS = {"и", "а", "но", "или", "да", "не", "ни", "что", "как", "так", "это",
    "в", "во", "на", "с", "со", "к", "ко", "у", "из", "за", "от", "до",
    "по", "для", "о", "об", "обо", "про", "при", "без", "над", "под",
    "я", "мы", "ты", "вы", "он", "она", "оно", "они", "мне", "меня",
    "мной", "мой", "моя", "моё", "мои", "твой", "ваш", "ваша", "ваши",
    "его", "ее", "её", "их", "же", "ли", "бы", "б", "то", "же",
    "когда", "где", "почему", "зачем", "кто", "тот", "та", "то", "те",
    "вот", "уже", "еще", "ещё", "только", "очень", "также",
    "пожалуйста", "сейчас", "потом",
    "url", "email", "mail", "page", "rub", "тел", "телефон",
    "номер", "страница", "ссылка"}

URL_PATTERN = r'https?://[^\s]+|www\.[^\s]+'
EMAIL_PATTERN = r'[\w.+-]+@[\w.-]+\.[A-Za-zА-Яа-я]{2,}'
PHONE_PATTERN = r'(?<!\d)(?:\+7|8)[\s\-()]*\d(?:[\s\-()]*\d){9}(?!\d)'
DATE_PATTERN = r'\b(?:\d{1,2}[./-]\d{1,2}[./-]\d{2,4}|\d{4}[./-]\d{1,2}[./-]\d{1,2})\b'
PRICE_PATTERN = (r'(?<!\w)\d+(?:[ \u00a0]\d{3})*(?:[.,]\d{1,2})?'
    r'\s*(?:руб(?:\.|лей|ля|ль)?|₽|р\.)(?!\w)')

# 1. Загрузка и первичный анализ данных
def loadData(file):
    with open(file, "r", encoding="utf-8-sig", newline="") as file:
        reader = csv.DictReader(file)
        rows = list(reader)
    print("Столбцы:", reader.fieldnames)
    print("Количество строк:", len(rows))
    for field in reader.fieldnames:
        missing = sum(
            1 for row in rows
            if row.get(field, "").strip() == ""
        )
        print("Пропуски в", field + ":", missing)
    return rows

# 3. Извлечение сущностей регулярными выражениями
def findEntities(text):
    ent = {
        "urls": re.findall(URL_PATTERN, text, re.IGNORECASE),
        "emails": re.findall(EMAIL_PATTERN, text, re.IGNORECASE),
        "phones": re.findall(PHONE_PATTERN, text, re.IGNORECASE),
        "dates": re.findall(DATE_PATTERN, text, re.IGNORECASE),
        "prices": re.findall(PRICE_PATTERN, text, re.IGNORECASE)
    }
    return ent

# 2. Базовая очистка текста
def clean(text):
    text = text.lower()
    text = re.sub(r"\s+", " ", text).strip()
    text = re.sub(r"([!?.,;:])\1+", r"\1", text)
    text = re.sub(r"[^\w\s!?.,;:%@/+\-()[\]₽]", " ", text, flags=re.UNICODE)
    text = re.sub(r"\s+", " ", text).strip()
    return text

# 4. Обезличивание данных
def hideData(text):
    text = clean(text)
    text = re.sub(URL_PATTERN, "[URL]", text, flags=re.IGNORECASE)
    text = re.sub(EMAIL_PATTERN, "[EMAIL]", text, flags=re.IGNORECASE)
    text = re.sub(PHONE_PATTERN, "[PHONE]", text, flags=re.IGNORECASE)
    text = re.sub(PRICE_PATTERN, "[PRICE]", text, flags=re.IGNORECASE)
    text = re.sub(DATE_PATTERN, "[DATE]", text, flags=re.IGNORECASE)
    text = re.sub(r"\s+", " ", text).strip()
    return text

# 5. Токенизация и удаление стоп-слов
def getTokens(text):
    text = re.sub(r"\[(?:URL|EMAIL|PHONE|DATE|PRICE)\]", " ", text, flags=re.IGNORECASE)
    words = re.findall(r"[а-яёa-z]+", text.lower())
    tokens = []
    for word in words:
        if word not in STOP_WORDS:
            tokens.append(word)
    return tokens

def getLemma(word):
    irregularWords = {"покупку": "покупка", "покупки": "покупка","покупкой": "покупка","покупать": "покупать",
        "купите": "купить","купил": "купить","купила": "купить","купили": "купить",
        "заказывал": "заказывать","заказывала": "заказывать","заказал": "заказать","заказала": "заказать","заказали": "заказать","заказов": "заказ","заказы": "заказ","заказами": "заказ",
        "вернуть": "вернуть","верните": "вернуть","вернули": "вернуть","вернул": "вернуть","вернула": "вернуть",
        "работает": "работать","работают": "работать","работал": "работать","работала": "работать","работать": "работать",
        "пришел": "прийти","пришла": "прийти","пришли": "прийти","приходил": "приходить",
        "получил": "получить","получила": "получить","получили": "получить","получать": "получать","получается": "получаться",
        "списали": "списать","списал": "списать","списала": "списать",
        "вернутся": "вернуться","вернут": "вернуть",
        "оформлено": "оформить","оформили": "оформить","оформить": "оформить",
        "прислали": "прислать","пришлите": "прислать","пришлите": "прислать",
        "ответьте": "ответить","ответить": "ответить",
        "звонить": "звонить",
        "делать": "делать","делает": "делать","делают": "делать","сделать": "сделать",
        "прошла": "пройти","прошли": "пройти","прошло": "пройти",
        "изменилась": "измениться","изменился": "измениться","изменились": "измениться",
        "добавления": "добавление","добавления": "добавление","добавить": "добавить","добавили": "добавить",
        "применяется": "применяться","применить": "применить",
        "оплатить": "оплатить","оплата": "оплата","оплаты": "оплата","оплатил": "оплатить","оплатили": "оплатить","оплачено": "оплатить",
        "неоплаченный": "неоплаченный",
        "отменили": "отменить","отменен": "отменить","отменили": "отменить",
        "нужен": "нужный","нужна": "нужный","нужно": "нужный","нужны": "нужный",
        "чека": "чек","чеки": "чек","чеком": "чек",
        "товара": "товар", "товары": "товар","товару": "товар","товаром": "товар",
        "ноутбука": "ноутбук","ноутбуки": "ноутбук",
        "мышку": "мышь","мышкой": "мышь",
        "корзине": "корзина","корзину": "корзина","корзины": "корзина",
        "скидка": "скидка","скидки": "скидка",
        "стоимость": "стоимость",
        "цены": "цена","цену": "цена","ценой": "цена",
        "страница": "страница","страницу": "страница","страницы": "страница",
        "телефон": "телефон","телефона": "телефон",
        "номера": "номер","номер": "номер",
        "даты": "дата","дату": "дата",
        "суммы": "сумма","сумму": "сумма",
        "цена": "цена","дата": "дата",
        "сумма": "сумма",
        "стоимость": "стоимость",
        "номер": "номер",
        "промокод": "промокод","промокоды": "промокод","промокода": "промокод"}

    if word in irregularWords:
        return irregularWords[word]

    endings = [("иями", "ия"), ("ами", "а"), ("ями", "я"),
        ("ого", "ый"), ("ему", "ый"), ("ому", "ый"),
        ("ими", "ый"), ("ыми", "ый"),
        ("ее", "ый"), ("ие", "ый"), ("ые", "ый"),
        ("ей", "я"), ("ов", ""), ("ев", ""),
        ("ам", ""), ("ям", ""), ("ах", ""), ("ях", ""),
        ("ом", ""), ("ем", ""), ("ой", ""), ("ий", ""),
        ("ый", ""), ("ые", ""), ("ое", ""), ("ее", ""),
        ("ия", "и"), ("иям", "ия"),
        ("а", ""), ("я", ""), ("ы", ""), ("и", ""),
        ("у", ""), ("ю", ""), ("е", ""), ("о", ""),
        ("ь", ""),
        ("ешь", "ть"), ("ишь", "ить"),
        ("ет", "ть"), ("ит", "ить"),
        ("ют", "ть"), ("ут", "ть"),
        ("ят", "ть"), ("ат", "ать"),
        ("ить", "ить"), ("ать", "ать"), ("ять", "ять")]

    for ending, replacement in endings:
        if len(word) > len(ending) + 2 and word.endswith(ending):
            return word[:-len(ending)] + replacement
    return word

# 6. Лемматизация
def getLemmas(tokens):
    return [getLemma(token) for token in tokens]

# 7. Формирование итогового датасета
def makeRow(row):
    original = row["message"]
    ent = findEntities(original)
    hidden = hideData(original)
    tokens = getTokens(hidden)
    lemmas = getLemmas(tokens)
    clean_text = " ".join(tokens)

    # Создаём новый словарь ТОЛЬКО с нужными полями,
    # исключая message_id, channel, created_at, message
    result = {
        "original_text": original,
        "urls": json.dumps(ent["urls"], ensure_ascii=False),
        "emails": json.dumps(ent["emails"], ensure_ascii=False),
        "phones": json.dumps(ent["phones"], ensure_ascii=False),
        "dates": json.dumps(ent["dates"], ensure_ascii=False),
        "prices": json.dumps(ent["prices"], ensure_ascii=False),
        "anonymized_text": hidden,
        "clean_text": clean_text,
        "tokens": json.dumps(tokens, ensure_ascii=False),
        "lemmas": json.dumps(lemmas, ensure_ascii=False)
    }
    return result

def makeData(rows):
    return [makeRow(row) for row in rows]

def topWords(rows, field=None):
    counter = Counter()
    for row in rows:
        if field is None:
            # для исходных строк поле "message" ещё есть
            words = re.findall(r"[а-яёa-z]+", row["message"].lower())
        else:
            words = json.loads(row[field])
        counter.update(words)
    return counter.most_common(20)

# 8. Частотный анализ
def showTop(old, new):
    oldTop = topWords(old)          # старые строки — с полем message
    newTop = topWords(new, "lemmas")  # новые строки — с полем lemmas
    print("До очистки:")
    for i, (word, count) in enumerate(oldTop, 1):
        print(i, word, count)
    print("После очистки:")
    for i, (word, count) in enumerate(newTop, 1):
        print(i, word, count)

# 9. Сохранение результата
def saveData(rows, file):
    # Только те поля, которые должны быть в файле
    fields = [
        "original_text",
        "urls",
        "emails",
        "phones",
        "dates",
        "prices",
        "anonymized_text",
        "clean_text",
        "tokens",
        "lemmas"
    ]
    with open(file, "w", encoding="utf-8-sig", newline="") as file:
        writer = csv.DictWriter(file, fieldnames=fields)
        writer.writeheader()
        writer.writerows(rows)

# 10. Качество кода и воспроизводимость
def main():
    old = loadData(INPUT)
    new = makeData(old)
    showTop(old, new)
    saveData(new, OUTPUT)
    print("Файл сохранён:", OUTPUT)

if __name__ == "__main__":
    main()