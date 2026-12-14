import base64
import os
from urllib.parse import quote

from flask import (
    Flask, request, redirect, url_for,
    session, render_template_string,
    send_from_directory, abort
)

app = Flask(__name__)
app.secret_key = "bereke_cafe_secret_key_2026"

CAFE_PHONE = "996559444035"

# =========================
# МЕНЮ ЖАНА БААЛАР
# =========================

MENU = {
    "Шаурма": [
        ("shawarma_classic", "Классикалык шаурма", 290),
        ("shawarma_cheese", "Сыр кошулган шаурма", 310),
        ("shawarma_chicken", "Тоок эттүү шаурма", 310),
        ("shawarma_mix", "Микс шаурма", 330),
        ("shawarma_assorti", "Ассорти шаурма", 360),
        ("shawarma_double", "Двойной шаурма", 450),
    ],
    "Комбо жана хот-дог": [
        ("hotdog", "Хот-дог", 120),
        ("hotdog_double", "Двойной хот-дог", 140),
        ("hotdog_chicken", "Тоок эттүү хот-дог", 160),
    ],
    "Пицца": [
        ("pizza_margarita", "Маргарита", 450),
        ("pizza_four_cheese", "Төрт сыр", 500),
        ("pizza_assorti", "Ассорти", 550),
        ("pizza_chicken", "Тоок эттүү пицца", 570),
        ("pizza_sausage", "Колбасалуу пицца", 540),
    ],
    "Гамбургеры": [
        ("burger_classic", "Классикалык бургер", 180),
        ("burger_chicken", "Чикен бургер", 200),
        ("burger_assorti", "Ассорти бургер", 210),
        ("burger_double", "Двойной бургер", 220),
        ("burger_cheese", "Чизбургер", 230),
        ("chicken_burger_cheese", "Чикен чизбургер", 220),
    ],
    "Крылышки": [
        ("wings_mini", "Мини крылышки", 175),
        ("wings_standard", "Стандарт крылышки", 230),
        ("wings_large", "Чоң порция крылышки", 300),
    ],
    "Суши жана роллдор": [
        ("california", "Калифорния", 410),
        ("philadelphia", "Филадельфия", 430),
        ("philadelphia_eel", "Филадельфия угорь", 450),
        ("roll_cucumber", "Огуречный ролл", 170),
        ("roll_chicken", "Тоок эттүү ролл", 190),
        ("roll_crab", "Крабовый ролл", 190),
    ],
    "Жареные роллы": [
        ("tempura_salmon", "Темпура лосось", 410),
        ("tempura_crab", "Темпура краб", 380),
        ("tempura_chicken", "Темпура тоок", 380),
        ("fried_set", "Жареный сет", 440),
        ("baked_salmon", "Запечённый лосось", 420),
        ("baked_crab", "Запечённый краб", 390),
    ],
    "Биринчи тамактар": [
        ("mastava", "Мастава", 250),
        ("chuchvara", "Чучвара", 280),
        ("kazakh_meat", "Казакча эт", 300),
        ("shorpo_beef", "Уй этинен шорпо", 320),
        ("shorpo_lamb", "Кой этинен шорпо", 330),
        ("dolma", "Долма", 300),
        ("nokhot_shorpo", "Нохот шорпо", 300),
        ("uyghur_lagman", "Уйгур лагман", 250),
        ("borsch", "Борщ", 210),
        ("bosso_lagman", "Босо лагман", 370),
        ("ashlyanfu", "Ашлянфу", 400),
    ],
    "Экинчи тамактар": [
        ("bifshteks", "Бифштекс", 300),
        ("gulyash_main", "Гуляш", 330),
        ("kuurdak", "Куурдак", 650),
        ("azu_et", "Азу эт", 600),
        ("kozo_dymdama", "Козо дымдама", 310),
        ("et_manty", "Эт манты", 300),
        ("khan_plov", "Хан плов", 220),
        ("cutlet_puree", "Котлет жана пюре", 250),
    ],
    "Салаттар": [
        ("combo_salad", "Комбо салат", 280),
        ("korean_carrot", "Корейче сабиз", 210),
        ("tomato_cucumber", "Помидор бадыраң", 210),
        ("olivier", "Оливье", 250),
        ("fresh_salad", "Свежий салат", 260),
        ("caesar", "Цезарь", 350),
        ("greek_salad", "Грек салаты", 300),
    ],
    "Блиндер": [
        ("pancake_meat", "Эт кошулган блин", 90),
        ("pancake_cottage", "Творог кошулган блин", 95),
        ("pancake_chicken", "Тоок эттүү блин", 100),
    ],
    "Чай жана кофе": [
        ("tea_glass", "Чай стакан", 15),
        ("tea_lemon", "Лимондуу чай", 20),
        ("tea_black", "Кара чай", 20),
        ("tea_green", "Көк чай", 20),
        ("coffee_3in1", "Кофе 3 в 1", 40),
        ("coffee_milk", "Сүттүү кофе", 50),
        ("lemon_plate", "Лимон", 60),
    ],
}

# =========================
# АР БИР ТАМАКТЫН ӨЗҮНЧӨ КУРАМЫ
# =========================

DISH_DETAILS = {
    "shawarma_classic": "Лаваш, уй эти, капуста, помидор, бадыраң, картошка фри жана фирмалык соус.",
    "shawarma_cheese": "Лаваш, уй эти, сыр, капуста, помидор, бадыраң жана сарымсак соусу.",
    "shawarma_chicken": "Лаваш, маринаддалган тоок эти, капуста, помидор, бадыраң жана соус.",
    "shawarma_mix": "Лаваш, уй эти, тоок эти, капуста, помидор, бадыраң жана фирмалык соус.",
    "shawarma_assorti": "Лаваш, уй эти, тоок эти, сыр, капуста, помидор, бадыраң жана соус.",
    "shawarma_double": "Лаваш, эки порция эт, капуста, помидор, бадыраң жана фирмалык соус.",

    "hotdog": "Хот-дог булочкасы, сосиска, кетчуп, майонез жана горчица.",
    "hotdog_double": "Хот-дог булочкасы, эки сосиска, кетчуп, майонез жана горчица.",
    "hotdog_chicken": "Булочка, тоок сосискасы, салат жалбырагы, кетчуп жана майонез.",

    "pizza_margarita": "Пицца камыры, томат соусу, моцарелла сыры, помидор жана райхан.",
    "pizza_four_cheese": "Пицца камыры, моцарелла, чеддер, пармезан, дорблю сырлары жана соус.",
    "pizza_assorti": "Пицца камыры, сыр, колбаса, тоок эти, козу карын, помидор жана соус.",
    "pizza_chicken": "Пицца камыры, тоок эти, сыр, помидор, татымалдар жана томат соусу.",
    "pizza_sausage": "Пицца камыры, колбаса, моцарелла сыры, томат соусу жана татымалдар.",

    "burger_classic": "Булочка, уй эти котлетасы, салат жалбырагы, помидор жана фирмалык соус.",
    "burger_chicken": "Булочка, тоок котлетасы, салат жалбырагы, помидор жана соус.",
    "burger_assorti": "Булочка, уй эти котлетасы, сыр, помидор, бадыраң жана соус.",
    "burger_double": "Булочка, эки уй эти котлетасы, сыр, салат жалбырагы жана соус.",
    "burger_cheese": "Булочка, уй эти котлетасы, сыр, помидор, салат жалбырагы жана соус.",
    "chicken_burger_cheese": "Булочка, тоок котлетасы, сыр, салат жалбырагы, помидор жана соус.",

    "wings_mini": "Тоок канаттары, туз, кара мурч, паприка жана атайын маринад. 3 даана.",
    "wings_standard": "Тоок канаттары, туз, кара мурч, паприка жана атайын маринад. 6 даана.",
    "wings_large": "Тоок канаттары, туз, кара мурч, паприка жана атайын маринад. 10 даана.",

    "california": "Күрүч, нори, краб таякчасы, бадыраң, авокадо жана кунжут.",
    "philadelphia": "Күрүч, нори, лосось, каймак сыр жана бадыраң.",
    "philadelphia_eel": "Күрүч, нори, жылан балык, каймак сыр, бадыраң жана унаги соусу.",
    "roll_cucumber": "Күрүч, нори, жаңы бадыраң жана кунжут.",
    "roll_chicken": "Күрүч, нори, тоок эти, каймак сыр жана бадыраң.",
    "roll_crab": "Күрүч, нори, краб таякчасы, бадыраң жана каймак сыр.",

    "tempura_salmon": "Күрүч, нори, лосось, каймак сыр жана кытырак темпура камыры.",
    "tempura_crab": "Күрүч, нори, краб таякчасы, каймак сыр жана темпура камыры.",
    "tempura_chicken": "Күрүч, нори, тоок эти, каймак сыр жана кытырак темпура камыры.",
    "fried_set": "Күрүч, нори, лосось, краб, тоок эти, сыр жана темпура камыры.",
    "baked_salmon": "Күрүч, нори, лосось, каймак сыр жана үстүнө бышырылган сыр соусу.",
    "baked_crab": "Күрүч, нори, краб таякчасы, каймак сыр жана бышырылган соус.",

    "mastava": "Күрүч, уй эти, картошка, сабиз, пияз, помидор жана көк чөп.",
    "chuchvara": "Камыр, майдаланган уй эти, пияз, сорпо, көк чөп жана татымалдар.",
    "kazakh_meat": "Уй эти, камыр, пияз, сорпо жана көк чөп.",
    "shorpo_beef": "Уй эти, картошка, сабиз, пияз, болгар калемпири жана татымалдар.",
    "shorpo_lamb": "Кой эти, картошка, сабиз, пияз, көк чөп жана татымалдар.",
    "dolma": "Жүзүм жалбырагы, майдаланган эт, күрүч, пияз жана татымалдар.",
    "nokhot_shorpo": "Уй эти, нохот, картошка, сабиз, пияз жана татымалдар.",
    "uyghur_lagman": "Колдо жасалган кесме, уй эти, болгар калемпири, помидор, пияз жана соус.",
    "borsch": "Кызылча, капуста, картошка, сабиз, уй эти, помидор жана каймак.",
    "bosso_lagman": "Кесме, уй эти, болгар калемпири, пияз, капуста жана атайын соус.",
    "ashlyanfu": "Крахмал кесмеси, буудай кесмеси, крахмал желеси, уксус жана ачуу соус.",

    "bifshteks": "Уй эти фаршы, жумуртка, пияз, туз, мурч жана гарнир.",
    "gulyash_main": "Уй эти, пияз, сабиз, томат соусу, татымалдар жана гарнир.",
    "kuurdak": "Кой эти, картошка, пияз, май, сарымсак жана татымалдар.",
    "azu_et": "Уй эти, картошка, туздалган бадыраң, пияз, томат жана татымалдар.",
    "kozo_dymdama": "Кой эти, картошка, сабиз, капуста, пияз жана татымалдар.",
    "et_manty": "Жука камыр, майдаланган уй эти, пияз, туз жана мурч.",
    "khan_plov": "Күрүч, уй эти, сабиз, пияз, өсүмдүк майы жана татымалдар.",
    "cutlet_puree": "Эт котлетасы, картошка пюреси, сүт, май жана татымалдар.",

    "combo_salad": "Помидор, бадыраң, капуста, сабиз, жашылчалар жана фирмалык соус.",
    "korean_carrot": "Сабиз, сарымсак, уксус, өсүмдүк майы, кориандр жана татымалдар.",
    "tomato_cucumber": "Жаңы помидор, бадыраң, пияз, көк чөп жана өсүмдүк майы.",
    "olivier": "Картошка, сабиз, жумуртка, колбаса, жашыл буурчак, бадыраң жана майонез.",
    "fresh_salad": "Помидор, бадыраң, болгар калемпири, салат жалбырагы жана көк чөп.",
    "caesar": "Тоок эти, салат жалбырагы, помидор, сухарик, пармезан жана Цезарь соусу.",
    "greek_salad": "Помидор, бадыраң, болгар калемпири, зайтун, фета сыры жана зайтун майы.",

    "pancake_meat": "Блин камыры, уй эти фаршы, пияз, туз жана кара мурч.",
    "pancake_cottage": "Блин камыры, быштак, шекер жана ваниль.",
    "pancake_chicken": "Блин камыры, тоок эти, пияз, туз жана татымалдар.",

    "tea_glass": "Кара чай жана таза ысык суу.",
    "tea_lemon": "Кара чай, лимон кесими жана ысык суу.",
    "tea_black": "Кара чайдын жалбырагы жана ысык суу.",
    "tea_green": "Көк чайдын жалбырагы жана ысык суу.",
    "coffee_3in1": "Эритилүүчү кофе, сүт кошулмасы жана шекер.",
    "coffee_milk": "Кофе, сүт жана каалоого жараша шекер.",
    "lemon_plate": "Жаңы кесилген лимон тилимдери.",
}

# =========================
# ИНТЕРНЕТСИЗ КАТЕГОРИЯ СҮРӨТТӨРҮ
# =========================

CATEGORY_EMOJI = {
    "Шаурма": "🌯",
    "Комбо жана хот-дог": "🌭",
    "Пицца": "🍕",
    "Гамбургеры": "🍔",
    "Крылышки": "🍗",
    "Суши жана роллдор": "🍣",
    "Жареные роллы": "🍤",
    "Биринчи тамактар": "🍲",
    "Экинчи тамактар": "🍛",
    "Салаттар": "🥗",
    "Блиндер": "🥞",
    "Чай жана кофе": "☕",
}


def make_category_image(emoji, title):
    safe_title = (
        title.replace("&", "&amp;")
        .replace("<", "&lt;")
        .replace(">", "&gt;")
    )

    svg = f"""
    <svg xmlns="http://www.w3.org/2000/svg"
         width="500" height="260" viewBox="0 0 500 260">
      <defs>
        <linearGradient id="bg" x1="0" y1="0" x2="1" y2="1">
          <stop offset="0%" stop-color="#fff0c9"/>
          <stop offset="100%" stop-color="#f4c77c"/>
        </linearGradient>
      </defs>
      <rect width="500" height="260" rx="28" fill="url(#bg)"/>
      <circle cx="410" cy="50" r="85" fill="#ffffff" opacity=".22"/>
      <circle cx="65" cy="220" r="90" fill="#ffffff" opacity=".20"/>
      <text x="250" y="145" text-anchor="middle"
            font-size="110">{emoji}</text>
      <text x="250" y="225" text-anchor="middle"
            font-size="25" font-family="Arial"
            font-weight="bold" fill="#56391e">{safe_title}</text>
    </svg>
    """

    encoded = base64.b64encode(svg.encode("utf-8")).decode("ascii")
    return "data:image/svg+xml;base64," + encoded


CATEGORY_IMAGES = {
    category: make_category_image(
        CATEGORY_EMOJI.get(category, "🍽️"), category
    )
    for category in MENU
}

# =========================
# ТАМАКТАРДЫН СҮРӨТТӨРҮ
# static/images/ папкасына <item_id>.jpg салсаңыз, ошол көрүнөт.
# Сүрөт жок болсо — автоматтык сүрөтчө көрүнөт.
# =========================

IMAGE_EXTENSIONS = (".jpg", ".jpeg", ".png", ".webp")


def make_dish_image(emoji, title):
    safe_title = (
        title.replace("&", "&amp;")
        .replace("<", "&lt;")
        .replace(">", "&gt;")
    )

    svg = f"""
    <svg xmlns="http://www.w3.org/2000/svg"
         width="400" height="240" viewBox="0 0 400 240">
      <defs>
        <linearGradient id="bg" x1="0" y1="0" x2="1" y2="1">
          <stop offset="0%" stop-color="#fff0c9"/>
          <stop offset="100%" stop-color="#f4c77c"/>
        </linearGradient>
      </defs>
      <rect width="400" height="240" fill="url(#bg)"/>
      <circle cx="330" cy="40" r="70" fill="#ffffff" opacity=".22"/>
      <circle cx="50" cy="205" r="75" fill="#ffffff" opacity=".20"/>
      <text x="200" y="135" text-anchor="middle"
            font-size="90">{emoji}</text>
      <text x="200" y="205" text-anchor="middle"
            font-size="20" font-family="Arial"
            font-weight="bold" fill="#56391e">{safe_title}</text>
    </svg>
    """

    encoded = base64.b64encode(svg.encode("utf-8")).decode("ascii")
    return "data:image/svg+xml;base64," + encoded


def find_dish_photo(item_id):
    """Сүрөттү static/images папкасынан, же негизги папкадан издейт.
    hotdog.jpg, hotdog.jpeg, hotdog.jpg.jpg сыяктуу аттарды тааныйт."""
    search_dirs = [
        os.path.join(app.static_folder, "images"),
        app.root_path,
    ]

    prefix = item_id.lower() + "."

    for folder in search_dirs:
        if not os.path.isdir(folder):
            continue

        for filename in sorted(os.listdir(folder)):
            name = filename.lower()

            if name.startswith(prefix) and name.endswith(IMAGE_EXTENSIONS):
                return folder, filename

    return None


def get_dish_image(dish):
    if find_dish_photo(dish["id"]):
        return url_for("dish_photo", item_id=dish["id"])

    emoji = CATEGORY_EMOJI.get(dish["category"], "🍽️")
    return make_dish_image(emoji, dish["name"])


# =========================
# ТАМАКТАРДЫ ДАЯРДОО
# =========================

ITEMS = {}

for category, dishes in MENU.items():
    for item_id, name, price in dishes:
        ITEMS[item_id] = {
            "id": item_id,
            "name": name,
            "price": price,
            "category": category,
            "composition": DISH_DETAILS.get(
                item_id, "Курамы көрсөтүлгөн эмес."
            ),
        }


# =========================
# HTML ЖАНА ДИЗАЙН
# =========================

HTML = """
<!DOCTYPE html>
<html lang="ky">
<head>
<meta charset="UTF-8">
<meta name="viewport" content="width=device-width, initial-scale=1.0">
<title>Береке — кафе менюсу</title>

<style>
*{box-sizing:border-box}
body{
    margin:0;
    font-family:Arial,sans-serif;
    background:#f7f5ef;
    color:#252525;
}
header{
    background:linear-gradient(135deg,#183b2b,#286344);
    color:white;
    text-align:center;
    padding:28px 15px;
}
header h1{
    margin:0 0 10px;
    font-size:36px;
}
header p{margin:6px 0}
nav{
    display:flex;
    justify-content:center;
    flex-wrap:wrap;
    gap:18px;
    padding:16px;
    background:white;
    box-shadow:0 2px 8px #0000000c;
}
nav a{
    color:#24583d;
    text-decoration:none;
    font-weight:bold;
}
main{
    max-width:1150px;
    margin:25px auto;
    padding:0 15px;
}
.filters{
    display:flex;
    gap:10px;
    margin-bottom:22px;
}
.filters input{
    width:100%;
    padding:13px;
    border:1px solid #ddd;
    border-radius:10px;
    font-size:16px;
}
.category-header{
    display:flex;
    align-items:center;
    gap:14px;
    margin:28px 0 14px;
}
.category-image{
    width:125px;
    height:85px;
    object-fit:cover;
    border-radius:12px;
    flex-shrink:0;
}
.category-header h2{
    margin:0;
    color:#183b2b;
}
.grid{
    display:grid;
    grid-template-columns:repeat(auto-fit,minmax(230px,1fr));
    gap:16px;
    margin-bottom:25px;
}
.card{
    background:white;
    border:1px solid #e9e4da;
    border-radius:14px;
    padding:14px;
    box-shadow:0 4px 14px #0000000d;
    overflow:hidden;
}
.dish-image{
    display:block;
    width:100%;
    height:160px;
    object-fit:cover;
    border-radius:10px;
    margin-bottom:10px;
    background:#f4e7cc;
}
.cart-thumb{
    width:56px;
    height:56px;
    object-fit:cover;
    border-radius:8px;
    flex-shrink:0;
}
.cart-info{
    display:flex;
    align-items:center;
    gap:12px;
}
.card h3{
    margin:0 0 9px;
    color:#183b2b;
}
.price{
    font-size:19px;
    font-weight:bold;
    color:#b46a19;
    margin:10px 0;
}
.composition{
    color:#666;
    font-size:13px;
    line-height:1.5;
    min-height:40px;
}
button,.btn{
    display:inline-block;
    border:0;
    background:#23623e;
    color:white;
    padding:11px 15px;
    border-radius:9px;
    cursor:pointer;
    text-decoration:none;
    font-weight:bold;
}
button:hover,.btn:hover{background:#17472b}
.card form{margin-top:12px}
.cart-box{
    background:white;
    padding:20px;
    border-radius:14px;
    margin:20px 0;
    box-shadow:0 4px 14px #0000000d;
}
.cart-row{
    display:flex;
    justify-content:space-between;
    align-items:center;
    gap:10px;
    border-bottom:1px solid #eee;
    padding:12px 0;
}
.cart-row form{display:inline}
.small-btn{
    padding:6px 10px;
    margin:2px;
}
.danger{background:#a83232}
.total{
    font-size:23px;
    font-weight:bold;
    color:#183b2b;
    margin:20px 0;
}
input,textarea{
    padding:12px;
    border:1px solid #ddd;
    border-radius:8px;
    width:100%;
    margin:6px 0 12px;
    font-size:15px;
}
footer{
    background:#183b2b;
    color:white;
    text-align:center;
    padding:25px 15px;
    margin-top:35px;
}
.empty{text-align:center;padding:35px}
@media(max-width:700px){
  header h1{font-size:27px}
  main{margin:18px auto}
  .grid{
    grid-template-columns:repeat(2,minmax(0,1fr));
    gap:10px
  }
  .card{padding:10px}
  .card h3{font-size:15px}
  .composition{font-size:12px}
  .card button{font-size:13px;padding:10px 6px}
  .category-image{width:100px;height:72px}
  .dish-image{height:110px}
}
@media(max-width:360px){
  .grid{grid-template-columns:1fr}
  .category-image{width:82px;height:65px}
}
</style>
</head>

<body>
<header>
    <h1>🍽️ БЕРЕКЕ</h1>
    <p>Даамдуу тамактар — жагымдуу баалар!</p>
    <p>📍 Ош шаары, Касымбекова көчөсү, 7</p>
    <p>📞 0559 444 035</p>
    <p>🕒 24/7 — күнү-түнү, жумасына 7 күн</p>
</header>

<nav>
    <a href="/">Башкы бет</a>
    <a href="/cart">🛒 Себет ({{ cart_count }})</a>
    <a href="/contact">Байланыш</a>
</nav>

<main>

{% if page == 'menu' %}

    <div class="filters">
        <input id="search" type="text"
               placeholder="Тамакты издөө..."
               oninput="filterDishes()">
    </div>

    {% for category, dishes in menu.items() %}
    <section class="category-section">

        <div class="category-header">
            <img class="category-image"
                 src="{{ category_images[category] }}"
                 alt="{{ category }}">
            <h2>{{ category }}</h2>
        </div>

        <div class="grid">
            {% for dish in dishes %}
            <div class="card dish-card">

                <img src="{{ dish.image }}"
                     alt="{{ dish.name }}"
                     class="dish-image"
                     loading="lazy">

                <h3>{{ dish.name }}</h3>

                <div class="composition">
                    <strong>Курамы:</strong>
                    {{ dish.composition }}
                </div>

                <div class="price">
                    {{ dish.price }} сом
                </div>

                <form action="/add" method="POST">
                    <input type="hidden" name="item_id"
                           value="{{ dish.id }}">
                    <button type="submit">Себетке кошуу</button>
                </form>
            </div>
            {% endfor %}
        </div>
    </section>
    {% endfor %}

{% elif page == 'cart' %}

    <h2>🛒 Сиздин себетиңиз</h2>

    {% if cart_items %}
    <div class="cart-box">

        {% for item in cart_items %}
        <div class="cart-row">
            <div class="cart-info">
                <img class="cart-thumb" src="{{ item.image }}"
                     alt="{{ item.name }}">
                <div>
                    <strong>{{ item.name }}</strong><br>
                    {{ item.price }} сом × {{ item.quantity }}
                </div>
            </div>

            <div>
                <form action="/update" method="POST">
                    <input type="hidden" name="item_id"
                           value="{{ item.id }}">
                    <input type="hidden" name="action" value="minus">
                    <button class="small-btn" type="submit">−</button>
                </form>

                <strong>{{ item.subtotal }} сом</strong>

                <form action="/update" method="POST">
                    <input type="hidden" name="item_id"
                           value="{{ item.id }}">
                    <input type="hidden" name="action" value="plus">
                    <button class="small-btn" type="submit">+</button>
                </form>

                <form action="/remove" method="POST">
                    <input type="hidden" name="item_id"
                           value="{{ item.id }}">
                    <button class="small-btn danger"
                            type="submit">Өчүрүү</button>
                </form>
            </div>
        </div>
        {% endfor %}

        <div class="total">Жалпы: {{ total }} сом</div>

        <form action="/checkout" method="POST">
            <h3>Заказ берүү</h3>

            <label>Атыңыз:</label>
            <input name="customer_name" required
                   placeholder="Атыңызды жазыңыз">

            <label>Телефон номериңиз:</label>
            <input name="customer_phone" required
                   placeholder="0555 123 456">

            <label>Дарегиңиз:</label>
            <textarea name="address" required
                      placeholder="Жеткирүү дарегиңиз"></textarea>

            <button type="submit">
                WhatsApp аркылуу заказ берүү
            </button>
        </form>

        <br>

        <form action="/clear" method="POST">
            <button class="danger" type="submit">
                Себетти тазалоо
            </button>
        </form>

    </div>

    {% else %}
    <div class="cart-box empty">
        <h3>Себетиңиз азырынча бош.</h3>
        <a class="btn" href="/">Менюга кайтуу</a>
    </div>
    {% endif %}

{% elif page == 'contact' %}

    <div class="cart-box">
        <h2>Байланыш</h2>
        <p><strong>Кафе:</strong> Береке</p>
        <p><strong>Дарек:</strong> Ош шаары, Касымбекова көчөсү, 7</p>
        <p><strong>Телефон:</strong> 0559 444 035</p>
        <p><strong>Иштөө убактысы:</strong> 24/7</p>

        <a class="btn"
           href="https://wa.me/996559444035"
           target="_blank">
           WhatsApp аркылуу байланышуу
        </a>
    </div>

{% endif %}

</main>

<footer>
    <h3>🍽️ БЕРЕКЕ</h3>
    <p>Даамдуу тамактар сиз үчүн!</p>
    <p>Ош шаары, Касымбекова көчөсү, 7</p>
    <p>24/7 — күнү-түнү, жумасына 7 күн</p>
    <p>© 2026 Береке кафе</p>
</footer>

<script>
function filterDishes(){
    const query = document.getElementById("search")
        .value.toLowerCase().trim();

    document.querySelectorAll(".category-section").forEach(section => {
        let visible = 0;

        section.querySelectorAll(".dish-card").forEach(card => {
            const match = card.innerText.toLowerCase().includes(query);

            card.style.display = match ? "" : "none";

            if(match) visible++;
        });

        section.style.display = visible ? "" : "none";
    });
}
</script>

</body>
</html>
"""


# =========================
# СЕБЕТ ФУНКЦИЯЛАРЫ
# =========================

def get_cart():
    return session.get("cart", {})


def cart_count():
    return sum(get_cart().values())


def make_cart_items():
    result = []
    total = 0

    for item_id, quantity in get_cart().items():
        if item_id not in ITEMS:
            continue

        dish = ITEMS[item_id]
        subtotal = dish["price"] * quantity
        total += subtotal

        result.append({
            **dish,
            "image": get_dish_image(dish),
            "quantity": quantity,
            "subtotal": subtotal,
        })

    return result, total


# =========================
# БАШКЫ БЕТ
# =========================

@app.route("/")
def index():
    menu = {}

    for category, dishes in MENU.items():
        menu[category] = [
            {**ITEMS[item_id], "image": get_dish_image(ITEMS[item_id])}
            for item_id, name, price in dishes
        ]

    return render_template_string(
        HTML,
        page="menu",
        menu=menu,
        category_images=CATEGORY_IMAGES,
        cart_count=cart_count(),
    )


# =========================
# ТАМАКТЫН СҮРӨТҮ
# =========================

@app.route("/photo/<item_id>")
def dish_photo(item_id):
    if item_id not in ITEMS:
        abort(404)

    found = find_dish_photo(item_id)

    if not found:
        abort(404)

    folder, filename = found
    return send_from_directory(folder, filename, max_age=3600)


# =========================
# СЕБЕТКЕ КОШУУ
# =========================

@app.route("/add", methods=["POST"])
def add_to_cart():
    item_id = request.form.get("item_id")

    if item_id in ITEMS:
        cart = get_cart()
        cart[item_id] = cart.get(item_id, 0) + 1
        session["cart"] = cart

    return redirect(url_for("index"))


# =========================
# СЕБЕТТИ КӨРҮҮ
# =========================

@app.route("/cart")
def cart_page():
    items, total = make_cart_items()

    return render_template_string(
        HTML,
        page="cart",
        cart_items=items,
        total=total,
        cart_count=cart_count(),
    )


# =========================
# САНЫН ӨЗГӨРТҮҮ
# =========================

@app.route("/update", methods=["POST"])
def update_cart():
    item_id = request.form.get("item_id")
    action = request.form.get("action")
    cart = get_cart()

    if item_id in cart:
        if action == "plus":
            cart[item_id] += 1

        elif action == "minus":
            cart[item_id] -= 1

            if cart[item_id] <= 0:
                del cart[item_id]

    session["cart"] = cart

    return redirect(url_for("cart_page"))


# =========================
# ТАМАКТЫ ӨЧҮРҮҮ
# =========================

@app.route("/remove", methods=["POST"])
def remove_item():
    item_id = request.form.get("item_id")
    cart = get_cart()

    cart.pop(item_id, None)
    session["cart"] = cart

    return redirect(url_for("cart_page"))


# =========================
# СЕБЕТТИ ТАЗАЛОО
# =========================

@app.route("/clear", methods=["POST"])
def clear_cart():
    session["cart"] = {}
    return redirect(url_for("cart_page"))


# =========================
# WHATSAPP АРКЫЛУУ ЗАКАЗ
# =========================

@app.route("/checkout", methods=["POST"])
def checkout():
    items, total = make_cart_items()

    if not items:
        return redirect(url_for("cart_page"))

    customer_name = request.form.get(
        "customer_name", ""
    ).strip()

    customer_phone = request.form.get(
        "customer_phone", ""
    ).strip()

    address = request.form.get(
        "address", ""
    ).strip()

    if not customer_name or not customer_phone or not address:
        return redirect(url_for("cart_page"))

    message = (
        "Саламатсызбы! Береке кафесинен заказ бергим келет.\n\n"
        f"Аты: {customer_name}\n"
        f"Телефон: {customer_phone}\n"
        f"Дарек: {address}\n\n"
        "Заказ:\n"
    )

    for item in items:
        message += (
            f"{item['name']} — {item['quantity']} даана "
            f"× {item['price']} сом = {item['subtotal']} сом\n"
        )

    message += f"\nЖалпы сумма: {total} сом"

    whatsapp_url = (
        "https://wa.me/"
        + CAFE_PHONE
        + "?text="
        + quote(message)
    )

    return redirect(whatsapp_url)


# =========================
# БАЙЛАНЫШ БЕТИ
# =========================

@app.route("/contact")
def contact():
    return render_template_string(
        HTML,
        page="contact",
        cart_count=cart_count(),
    )


# =========================
# САЙТТЫН ИШТЕП ЖАТКАНЫН ТЕКШЕРҮҮ
# =========================

@app.route("/health")
def health():
    return "Береке кафесинин сайты иштеп жатат!"


# =========================
# СЕРВЕРДИ ИШКЕ КИРГИЗҮҮ
# =========================

if __name__ == "__main__":
    app.run(debug=True)
