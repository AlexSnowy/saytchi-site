# -*- coding: utf-8 -*-
# Уникальные «фишки» каждого демо-сайта (uz/ru). Фото — Unsplash.
FOOD = ["photo-1671048116858-e8ef69175b2d", "photo-1560433754-64950714d6f2", "photo-1672478694242-f95b5a4b21ab",
        "photo-1661994215679-cde7c2c5c060", "photo-1580069491658-8220b0e8722d", "photo-1743414256055-05993b349771"]
CLOTH = ["photo-1544441893-675973e31985", "photo-1495121605193-b116b5b9c5fe", "photo-1479064555552-3ef4979f8908",
         "photo-1489987707025-afc232f7ea0f", "photo-1613461920867-9ea115fee900", "photo-1523381294911-8d3cead13475"]
BEAUTY = ["photo-1606168054091-74617220d1db", "photo-1658051054903-a30911f121d3", "photo-1512068649556-7660a0585373",
          "photo-1619249139263-cf884620e485", "photo-1647462741351-4e7a5e7317c7", "photo-1678709301773-2cdd0ede67cf"]

def L(uz, ru): return {"uz": uz, "ru": ru}

X = {
 "restoran": dict(
   kind="menu",
   title=L("Onlayn menyu — savatga qo'shing", "Онлайн-меню — добавляйте в корзину"),
   sub=L("Taomni tanlang, savatga qo'shing va yetkazib berishga buyurtma bering. Buyurtma darhol oshxonaga keladi.", "Выберите блюдо, добавьте в корзину и закажите доставку. Заказ сразу уходит на кухню."),
   tabs=[L("Milliy taomlar", "Национальные блюда"), L("Somsa va non", "Самса и лепёшки"), L("Ichimliklar", "Напитки")],
   dishes=[(0, L("To'y oshi", "Свадебный плов"), 55000, FOOD[0]), (0, L("Qozon kabob", "Казан-кабоб"), 68000, FOOD[1]), (0, L("Lag'mon", "Лагман"), 38000, FOOD[3]),
           (1, L("Tandir somsa", "Самса из тандыра"), 12000, FOOD[2]), (1, L("Patir non", "Патыр"), 9000, FOOD[4]),
           (2, L("Ko'k choy (choynak)", "Зелёный чай (чайник)"), 8000, FOOD[5]), (2, L("Kompot", "Компот"), 10000, FOOD[4])],
   cart=L("Savat", "Корзина"), add=L("Qo'shish", "Добавить"), order=L("Buyurtma berish", "Оформить заказ"),
   done=L("Buyurtma qabul qilindi! Operator 5 daqiqada qo'ng'iroq qiladi.", "Заказ принят! Оператор перезвонит через 5 минут."),
   empty=L("Savat bo'sh", "Корзина пуста"),
   includes=L("Menyu va savat, stol bron qilish, yetkazib berish", "Меню с корзиной, бронь столов, доставка")),
 "stomatologiya": dict(
   kind="booking",
   title=L("Onlayn yozilish — 30 soniyada", "Онлайн-запись — за 30 секунд"),
   sub=L("Xizmat, kun va bo'sh vaqtni tanlang. Administrator yozilishni tasdiqlaydi.", "Выберите услугу, день и свободное время. Администратор подтвердит запись."),
   staff=[("DR", L("Dilshod Rahimov", "Дильшод Рахимов"), L("Terapevt · 15 yil", "Терапевт · 15 лет")),
          ("NA", L("Nilufar Azimova", "Нилуфар Азимова"), L("Ortodont · 11 yil", "Ортодонт · 11 лет")),
          ("BK", L("Bobur Karimov", "Бобур Каримов"), L("Implantolog · 9 yil", "Имплантолог · 9 лет"))],
   staff_t=L("Shifokorlarimiz", "Наши врачи"),
   steps=[L("Xizmat", "Услуга"), L("Kun", "День"), L("Vaqt", "Время"), L("Kontakt", "Контакты")],
   done=L("Siz yozildingiz! SMS orqali tasdiq keladi.", "Вы записаны! Подтверждение придёт по SMS."),
   btn=L("Yozilish", "Записаться"), busy=L("band", "занято"),
   includes=L("Onlayn yozilish taqvimi, shifokorlar, narxlar", "Онлайн-запись по календарю, врачи, прайс")),
 "salon": dict(
   kind="booking",
   title=L("Ustani tanlang va yoziling", "Выберите мастера и запишитесь"),
   sub=L("Bo'sh vaqtlar real vaqtda ko'rinadi — qo'ng'iroqsiz.", "Свободные окна видны сразу — без звонков."),
   staff=[("LA", L("Lola", "Лола"), L("Soch ustasi", "Парикмахер-стилист")), ("MS", L("Madina", "Мадина"), L("Manikyur · pedikyur", "Маникюр · педикюр")),
          ("DY", L("Diyora", "Диёра"), L("Vizajist · qoshlar", "Визажист · брови"))],
   staff_t=L("Ustalarimiz", "Наши мастера"),
   steps=[L("Xizmat", "Услуга"), L("Kun", "День"), L("Vaqt", "Время"), L("Kontakt", "Контакты")],
   done=L("Yozildingiz! Ustangiz sizni kutadi.", "Вы записаны! Мастер будет вас ждать."),
   btn=L("Yozilish", "Записаться"), busy=L("band", "занято"),
   gallery_t=L("Ishlarimiz", "Наши работы"), gallery=BEAUTY,
   includes=L("Ustaga onlayn yozilish, portfolio, narxlar", "Онлайн-запись к мастеру, портфолио, прайс")),
 "remont": dict(
   kind="calc",
   title=L("Ta'mir narxini 1 daqiqada hisoblang", "Рассчитайте стоимость ремонта за 1 минуту"),
   sub=L("Maydonni va ta'mir turini tanlang — narx va muddat darhol ko'rinadi.", "Выберите площадь и тип ремонта — цена и срок видны сразу."),
   area=L("Maydon", "Площадь"), type_t=L("Ta'mir turi", "Тип ремонта"),
   types=[(L("Kosmetik", "Косметический"), 350000, 1.0), (L("Kapital", "Капитальный"), 900000, 2.2), (L("Dizaynerlik", "Дизайнерский"), 1500000, 3.0)],
   extras_t=L("Qo'shimcha", "Дополнительно"),
   extras=[(L("Elektrika", "Электрика"), 120000), (L("Santexnika", "Сантехника"), 150000), (L("Konditsioner o'rnatish", "Монтаж кондиционеров"), 40000)],
   total=L("Taxminiy narx", "Примерная стоимость"), days=L("Muddat", "Срок"), dayw=L("kun", "дней"),
   btn=L("Aniq smetani olish", "Получить точную смету"),
   done=L("Rahmat! O'lchovchi 1 soat ichida qo'ng'iroq qiladi.", "Спасибо! Замерщик перезвонит в течение часа."),
   includes=L("Ta'mir kalkulyatori, smeta so'rovi, kafolat", "Калькулятор ремонта, запрос сметы, гарантия")),
 "magazin": dict(
   kind="shop",
   title=L("Katalog", "Каталог"),
   sub=L("Mahsulotni tanlang, o'lchamni belgilang va Payme yoki Click orqali to'lang.", "Выберите товар, размер и оплатите через Payme или Click."),
   cats=[L("Hammasi", "Все"), L("Ustki kiyim", "Верхняя одежда"), L("Kundalik", "На каждый день"), L("Poyabzal", "Обувь")],
   products=[(2, L("Jinsi + krossovka to'plami", "Комплект джинсы + кеды"), 589000, CLOTH[0]), (1, L("Charm kurtka", "Кожаная куртка"), 1290000, CLOTH[1]),
             (3, L("Charm botinka", "Кожаные ботинки"), 749000, CLOTH[2]), (2, L("Klassik ko'ylak", "Классическая рубашка"), 259000, CLOTH[3]),
             (1, L("Jun palto", "Шерстяное пальто"), 1490000, CLOTH[4]), (2, L("Basic futbolka", "Базовая футболка"), 129000, CLOTH[5])],
   sizes=["S", "M", "L", "XL"], add=L("Savatga", "В корзину"), cart=L("Savat", "Корзина"),
   free=L("Bepul yetkazishgacha:", "До бесплатной доставки:"), freeok=L("Yetkazib berish bepul!", "Доставка бесплатно!"),
   pay=L("To'lash", "Оплатить"), empty=L("Savat bo'sh", "Корзина пуста"),
   done=L("Buyurtma rasmiylashtirildi! (demo: to'lov sahifasiga o'tiladi)", "Заказ оформлен! (демо: здесь откроется оплата)"),
   includes=L("Katalog, filtrlar, savat, Payme/Click", "Каталог, фильтры, корзина, Payme/Click")),
}
