# Loyihada nima o'zgardi va nega

Bu hujjat Sulton uchun. Maqsad: suhbatda loyihaning har bir qismini o'z so'zlaringiz bilan tushuntira olish.
Har bo'limni o'qib, kodni ochib solishtiring. Tushunmagan joyingizni chatda so'rang.

---

## 1. Loyiha g'oyasi (suhbatda birinchi aytiladigan gap)

> "Bu yangiliklar sayti. Unda maqolani faqat tahririyat jurnalistlari yozadi, qolganlar o'qiydi.
> Maqola nashr qilinishi uchun avtomatik qolipdan o'tishi kerak. Yangi jurnalistlarning maqolalarini
> esa muharrir tasdiqlaydi."

**Uchta rol:**

| Rol | Qanday bo'linadi | Nima qila oladi |
|---|---|---|
| O'quvchi | Oddiy ro'yxatdan o'tgan foydalanuvchi | O'qiydi, izoh yozadi |
| Jurnalist | `Journalists` guruhida | Maqola yozadi, o'z maqolalarini tahrirlaydi |
| Muharrir | `Editors` guruhida yoki superuser | Tasdiqlaydi, rad etadi, nashrdan oladi |

Jurnalistni **faqat muharrir** admin panelda qo'shadi. Ochiq ro'yxatdan o'tish faqat o'quvchi yaratadi.

---

## 2. Fayllar xaritasi

```
news/settings.py          sozlamalar
news_app/models.py        ma'lumotlar bazasi jadvallari
news_app/rules.py         NASHR QOLIPI (yangi fayl)
news_app/permissions.py   KIM NIMA QILA OLADI (yangi fayl)
news_app/views.py         sahifalar mantig'i
news_app/forms.py         formalar
news_app/urls.py          manzillar
news_app/signals.py       foydalanuvchiga avtomatik profil (yangi)
news_app/context_processors.py   navbar uchun ma'lumot (yangi)
news_app/templates/       HTML shablonlar (hammasi base.html dan meros oladi)
news_app/management/commands/seed_demo.py   demo ma'lumot yaratish buyrug'i
news_app/tests/           testlar
```

---

## 3. Modellar (`models.py`)

### Article — eng muhim o'zgarishlar

```python
class Status(models.TextChoices):
    DRAFT = 'draft', 'Qoralama'
    REVIEW = 'review', 'Tekshiruvda'
    PUBLISHED = 'published', 'Nashr etilgan'
    REJECTED = 'rejected', 'Rad etilgan'
```

- `TextChoices` — maydon faqat shu 4 qiymatdan birini olishi mumkin. Bazada `'draft'` saqlanadi,
  sahifada `'Qoralama'` ko'rinadi (`article.get_status_display()`).
- Yangi maydonlar: `lead` (qisqa mazmun), `source` (manba), `status`, `editor_note` (muharrir izohi),
  `created_at`, `updated_at`, `published_at`.
- `published_date` nomi `created_at` ga o'zgardi. Sabab: u aslida *yaratilgan* vaqt edi
  (`auto_now_add`). Endi *nashr qilingan* vaqt alohida: `published_at`.
- `content` dan `max_length=1000` olib tashlandi — yangilik uchun juda qisqa edi.

### Manager: `Article.published`

```python
class PublishedManager(models.Manager):
    def get_queryset(self):
        return super().get_queryset().filter(status=Article.Status.PUBLISHED)
```

`Article.objects.all()` — hamma maqolalar. `Article.published.all()` — faqat nashr etilganlar.
Har safar `.filter(status='published')` yozish o'rniga bitta joyda yozildi.

### Profile

Yangi maydonlar: `position` (lavozim: "Iqtisodiyot muxbiri"), `avatar` (rasm), `is_trusted` (ishonchli jurnalist).

### Comment (yangi)

`article` (ForeignKey), `author` (ForeignKey), `text`, `created_at`. Bitta maqolada ko'p izoh → One-to-Many.

### `related_name`

`author = ForeignKey(..., related_name='articles')` — endi foydalanuvchining maqolalari
`user.articles.all()` bilan olinadi (avval `user.article_set.all()` edi).

---

## 4. Migratsiyalar (eski ma'lumotlar yo'qolmasligi uchun)

- **0010** — qo'lda yozilgan. Yangi maydonlarni qo'shadi va `RunPython` bilan eski maqolalarni
  to'g'rilaydi: bo'sh sarlavhaga "Nomsiz maqola" qo'yadi, eski maqolalarni "nashr etilgan" qiladi.
  Ya'ni sizning bazangizdagi maqolalar saytda qoladi.
- **0011** — `makemigrations` yaratgan (Comment modeli, Profile maydonlari).
- **0012** — `Journalists` va `Editors` guruhlarini yaratadi. Avval maqola yozgan foydalanuvchilarni
  jurnalist qiladi. Har foydalanuvchiga profil yaratadi.

> Suhbat savoli: *"Mavjud ma'lumotlarni qanday ko'chirdingiz?"* → "Data migration — `RunPython` bilan."

---

## 5. Nashr qolipi (`rules.py`) — loyihaning "yuragi"

```python
def publication_problems(article):
    problems = []
    ...
    return problems
```

Funksiya maqolani tekshiradi va **muammolar ro'yxatini** qaytaradi. Ro'yxat bo'sh bo'lsa — maqola tayyor.

Nega `True/False` emas, ro'yxat? Chunki jurnalistga *nima* yetishmayotganini ko'rsatish kerak
("Lid juda qisqa", "Rasm yo'q"). Bu ro'yxat tahrirlash sahifasining o'ng tomonida ko'rinadi.

Raqamlar fayl boshida konstanta sifatida turibdi (`TITLE_MIN = 20` va h.k.) — o'zgartirish oson.

---

## 6. Rollar (`permissions.py`)

```python
def is_journalist(user):
    if not user.is_authenticated:
        return False
    return is_editor(user) or user.groups.filter(name=JOURNALISTS).exists()
```

Hamma ruxsat tekshiruvlari bitta faylda. View'lar faqat shu funksiyalarni chaqiradi:
`can_view`, `can_edit`, `can_delete`, `is_trusted`.

Nega bitta faylda? Agar qoida o'zgarsa (masalan, "muharrir ham o'chira olmasin"), faqat bitta joy o'zgaradi.

---

## 7. View'lar (`views.py`)

### O'z dekoratorlarimiz

```python
def journalist_required(view):
    @wraps(view)
    @login_required
    def wrapper(request, *args, **kwargs):
        if not is_journalist(request.user):
            raise PermissionDenied
        return view(request, *args, **kwargs)
    return wrapper
```

- `@login_required` — kirmagan bo'lsa, login sahifasiga yuboradi.
- Kirgan, lekin jurnalist bo'lmasa → `PermissionDenied` → **403** sahifa.
- Dekorator = funksiyani "o'rab oladigan" funksiya. Asosiy view'dan oldin tekshiruv qiladi.

### Muallif avtomatik

```python
article = form.save(commit=False)
article.author = request.user
article.save()
form.save_m2m()
```

- `commit=False` — obyekt yaratiladi, lekin bazaga hali yozilmaydi. Muallifni qo'shib, keyin saqlaymiz.
- `save_m2m()` — teglar (ManyToMany) faqat maqola bazada bo'lgandan keyin saqlanadi.
  `commit=False` ishlatilganda buni qo'lda chaqirish shart.

### Ikki tugma, bitta forma

Formada ikki tugma bor: `name="action" value="save"` va `value="submit"`.
View `request.POST.get('action')` orqali qaysi biri bosilganini biladi.

### `_submit` — jarayon mantig'i

1. Qolip tekshiriladi. Muammo bo'lsa → qaytaradi.
2. Ishonchli jurnalist/muharrir bo'lsa → **darhol nashr**.
3. Aks holda → **Tekshiruvda** holati, muharrir navbatiga tushadi.

Ishonchli bo'lmagan jurnalist *nashr etilgan* maqolani o'zgartirsa, maqola yana tekshiruvga tushadi.

### `@require_POST`

Tasdiqlash, rad etish, o'chirish kabi amallar faqat POST orqali. Sabab: GET havola orqali
(masalan, kimdir havolani yuborsa) maqola tasodifan o'chib ketmasligi kerak.

### Qidiruv: `Q` obyekt

```python
Q(title__icontains=query) | Q(lead__icontains=query) | Q(content__icontains=query)
```

`|` — "yoki". Sarlavha YOKI lid YOKI matnda so'z bo'lsa topadi. `icontains` — katta-kichik harfga qaramaydi.

### Sahifalash: `Paginator`

Har sahifada 9 ta maqola. `?page=2` — ikkinchi sahifa.

---

## 8. Login/Logout — Django'ning tayyor view'lari

Avval `sign_in`, `login_page`, `logout_user` qo'lda yozilgan edi. Endi:

```python
path('login/', auth_views.LoginView.as_view(...), name='login'),
path('logout/', auth_views.LogoutView.as_view(), name='logout'),
```

`LoginView` shablonni `registration/login.html` dan oladi. Logout endi **POST forma** orqali
(Django 5+ talabi, xavfsizroq). Navbardagi "Chiqish" tugmasi shuning uchun `<form>` ichida.

---

## 9. Signal (`signals.py`)

```python
@receiver(post_save, sender=settings.AUTH_USER_MODEL)
def create_profile(sender, instance, created, **kwargs):
    if created:
        Profile.objects.get_or_create(user=instance)
```

"Foydalanuvchi saqlanganda (post_save) va u yangi bo'lsa → profil yarat."
`apps.py` dagi `ready()` signalni ulaydi. Shuning uchun `user.profile` har doim mavjud.

---

## 10. Shablonlar

- `base.html` — navbar, footer, CSS bitta joyda. Boshqa sahifalar `{% extends "base.html" %}`
  va faqat `{% block content %}` ni to'ldiradi. Avval har sahifada `<head>` qayta yozilgan edi.
- `includes/` — qayta ishlatiladigan bo'laklar: maqola kartochkasi, sahifalash, holat belgisi.
  `{% include "includes/article_card.html" %}`.
- `context_processors.py` — navbar'dagi kategoriyalar har sahifada kerak. Har view'da
  `context` ga qo'shish o'rniga, context processor ularni avtomatik beradi.

---

## 11. API

`ArticleViewSet` endi `ReadOnlyModelViewSet` — faqat GET. **Avval API orqali login qilmagan odam
ham maqolani o'chira olardi** (ModelViewSet + ruxsat yo'q edi). Endi faqat nashr etilgan maqolalar
ko'rinadi, yozish yopiq (405).

---

## 12. Sozlamalar va repo tozaligi

- `SECRET_KEY` endi `os.environ.get('DJANGO_SECRET_KEY', ...)` — production'da muhit o'zgaruvchisidan.
  Eski kalit GitHub'da ochiq turgani uchun almashtirildi.
- `STATIC_ROOT` noto'g'ri edi (`news_app/static`): `collectstatic` admin fayllarini kodingiz ichiga
  ko'chirgan edi. Endi `staticfiles/` (Git'ga kirmaydi). 260 ta admin fayli va 51 MB video o'chirildi.
- `requirements.txt` — `pip install -r requirements.txt` bilan hamma kutubxona o'rnatiladi.
- `LogRequestMiddleware` faqat `DEBUG=True` bo'lganda ishlaydi.

---

## 13. Testlar (27 ta)

- `test_rules.py` — qolip qoidalari (qisqa sarlavha, katta harf, kichik rasm...).
- `test_workflow.py` — rollar: o'quvchi maqola yoza olmaydi (403), yangi jurnalist → tekshiruv,
  ishonchli → darhol nashr, muharrir tasdiqlaydi/rad etadi.
- `test_views.py` — qoralama hammaga ko'rinmaydi (404), qidiruv, izoh, API faqat o'qish.
- `conftest.py` — umumiy fixture'lar: `journalist`, `editor`, `make_article`...
  Fixture = test uchun oldindan tayyorlab beriladigan narsa.

---

## 14. Kompyuteringizda ishga tushirish

```bash
git fetch
git checkout portfolio-redesign
pip install -r requirements.txt
python manage.py migrate
python manage.py seed_demo
python manage.py runserver
```

Mavjud bazangiz ham ishlaydi — eski maqolalar "nashr etilgan" bo'ladi. O'zingizni muharrir qilish:
`python manage.py createsuperuser` yoki admin panelda o'z foydalanuvchingizni `Editors` guruhiga qo'shing.

---

## 15. Suhbatga tayyorgarlik — o'zingizga savollar

1. `TextChoices` nima uchun kerak?
2. `form.save(commit=False)` dan keyin nega `save_m2m()` chaqirildi?
3. 401/403/404 farqi nima? Loyihada qaysi biri qayerda chiqadi?
4. Nega amallar (`approve`, `delete`) faqat POST?
5. Signal nima? Uning o'rniga nima qilsa bo'lardi?
6. `select_related` va `prefetch_related` farqi? (`article_detail` view'ga qarang)
7. Yangi jurnalist maqolasi qanday yo'ldan o'tadi? (boshidan oxirigacha aytib bering)
8. Qolip nima uchun maqolaning *mazmunini* tekshira olmaydi?

Har biriga 2–3 jumlada o'zingiz javob yozing — chatda tekshirib beraman.
