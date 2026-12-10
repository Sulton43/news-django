"""Demo ma'lumotlar: python manage.py seed_demo

Saytni bo'sh bo'lmasligi uchun foydalanuvchilar, kategoriyalar va
maqolalar yaratadi. Faqat mahalliy ishlash (DEBUG=True) uchun.
Barcha maqolalar to'qima — demo matn.
"""
import colorsys
import random
from io import BytesIO

from django.conf import settings
from django.contrib.auth.models import Group, User
from django.core.files.base import ContentFile
from django.core.management.base import BaseCommand, CommandError
from django.utils import timezone
from PIL import Image, ImageDraw

from news_app.models import Article, Category, Comment, Tag
from news_app.permissions import EDITORS, JOURNALISTS
from news_app.rules import publication_problems

PASSWORD = 'demo12345'

USERS = [
    # username, ism, familiya, guruh, lavozim, ishonchli
    ('muharrir', 'Kamola', 'Yusupova', EDITORS, 'Bosh muharrir', True),
    ('dilnoza', 'Dilnoza', 'Karimova', JOURNALISTS, 'Iqtisodiyot muxbiri', True),
    ('aziz', 'Aziz', 'Rahimov', JOURNALISTS, 'Texnologiya muxbiri', False),
    ('oquvchi', 'Jasur', 'Toshev', None, '', False),
]

CATEGORIES = ['Jamiyat', 'Iqtisodiyot', 'Texnologiya', 'Sport', 'Madaniyat', 'Dunyo']

ARTICLES = [
    # sarlavha, kategoriya, teglar, muallif, holat
    ("Toshkentda yangi elektron avtobus yo'nalishlari ishga tushirildi", 'Jamiyat', ['transport', 'Toshkent'], 'dilnoza', 'published'),
    ("Kichik biznes uchun soliq hisobotini topshirish soddalashtirildi", 'Iqtisodiyot', ['soliq', 'biznes'], 'dilnoza', 'published'),
    ("Talabalar yaratgan mobil ilova xalqaro tanlovda g'olib bo'ldi", 'Texnologiya', ['startap', 'talabalar'], 'aziz', 'published'),
    ("Milliy terma jamoa saralash bosqichidagi navbatdagi o'yinga tayyorlanmoqda", 'Sport', ['futbol'], 'dilnoza', 'published'),
    ("Samarqandda an'anaviy hunarmandchilik festivali bo'lib o'tdi", 'Madaniyat', ['festival', 'Samarqand'], 'dilnoza', 'published'),
    ("Mintaqa davlatlari suv resurslaridan birgalikda foydalanish bo'yicha kelishdi", 'Dunyo', ['ekologiya'], 'dilnoza', 'published'),
    ("Qishloq maktablarida raqamli sinfxonalar soni ikki baravar oshdi", 'Jamiyat', ['ta\'lim', 'talabalar'], 'aziz', 'published'),
    ("Eksport hajmi yil boshidan buyon sezilarli darajada o'sdi", 'Iqtisodiyot', ['eksport', 'biznes'], 'dilnoza', 'published'),
    ("Sun'iy intellekt bo'yicha bepul kurslarga qabul boshlandi", 'Texnologiya', ['ta\'lim', 'startap'], 'aziz', 'review'),
    ("Yangi stadion qurilishi rejasi jamoatchilik muhokamasiga qo'yildi", 'Sport', ['futbol', 'Toshkent'], 'aziz', 'draft'),
]

LEAD = (
    "{title}. Bu haqda tahririyatimizga mas'ul tashkilot vakillari ma'lum qildi. "
    "Maqolada o'zgarishlar kimga ta'sir qilishi va keyingi qadamlar haqida batafsil so'z boradi."
)

PARAGRAPHS = [
    "Mas'ul tashkilot vakillarining ma'lum qilishicha, yangi tartib bir necha oylik tayyorgarlikdan keyin joriy etilmoqda. "
    "Tayyorgarlik davomida mutaxassislar boshqa shaharlar va davlatlar tajribasini o'rgangan, aholi va tadbirkorlar bilan uchrashuvlar o'tkazgan. "
    "Ularning fikrlari loyihaning yakuniy variantiga kiritilgan.",

    "Rasmiy ma'lumotlarga ko'ra, o'zgarishlar birinchi navbatda keng jamoatchilikka qulaylik yaratishga qaratilgan. "
    "Xususan, ortiqcha qog'ozbozlik kamayadi, xizmatlar tezroq ko'rsatiladi va jarayon shaffofroq bo'ladi. "
    "Mutaxassislar bu qaror uzoq muddatda iqtisodiy samara ham berishini ta'kidlamoqda.",

    "Shu bilan birga, ayrim ekspertlar yangi tizimni joriy etishda qiyinchiliklar bo'lishi mumkinligini aytmoqda. "
    "Ularning fikricha, odamlarga o'zgarishlarni tushuntirish, xodimlarni o'qitish va texnik muammolarni tez hal qilish muhim. "
    "Tashkilot bu borada maxsus ishonch telefoni ochilishini ma'lum qildi.",

    "Keyingi bosqichda natijalar har chorakda tahlil qilinib, jamoatchilikka e'lon qilib boriladi. "
    "Agar dastlabki natijalar ijobiy bo'lsa, tajriba boshqa hududlarga ham kengaytiriladi. "
    "Tahririyatimiz mavzuni kuzatishda davom etadi va yangi ma'lumotlar paydo bo'lishi bilan o'quvchilarimizga yetkazadi.",

    "Eslatib o'tamiz, bu sohada so'nggi yillarda bir qator islohotlar amalga oshirilgan. "
    "Ularning bir qismi yaxshi natija bergan bo'lsa, ayrimlari qayta ko'rib chiqilgan. "
    "Mutaxassislar har bir yangi qarorni aniq raqamlar asosida baholashni tavsiya qilmoqda.",
]


def make_cover(seed):
    """800×400 dan katta, oddiy gradientli muqova rasmi (demo uchun)."""
    rnd = random.Random(seed)
    width, height = 1200, 630
    hue = rnd.random()
    top = tuple(int(c * 255) for c in colorsys.hsv_to_rgb(hue, 0.55, 0.55))
    bottom = tuple(int(c * 255) for c in colorsys.hsv_to_rgb((hue + 0.08) % 1, 0.65, 0.25))
    img = Image.new('RGB', (width, height))
    draw = ImageDraw.Draw(img)
    for y in range(height):
        t = y / height
        draw.line([(0, y), (width, y)], fill=tuple(int(a + (b - a) * t) for a, b in zip(top, bottom)))
    for _ in range(6):
        r = rnd.randint(60, 260)
        x, y = rnd.randint(0, width), rnd.randint(0, height)
        draw.ellipse([x - r, y - r, x + r, y + r], outline=(255, 255, 255), width=2)
    buffer = BytesIO()
    img.save(buffer, format='JPEG', quality=85)
    return ContentFile(buffer.getvalue(), name=f'demo-{seed}.jpg')


class Command(BaseCommand):
    help = "Demo foydalanuvchilar, kategoriyalar va maqolalar yaratadi (faqat DEBUG rejimida)."

    def handle(self, *args, **options):
        if not settings.DEBUG:
            raise CommandError("seed_demo faqat DEBUG=True bo'lganda ishlaydi.")

        users = {}
        for username, first, last, group, position, trusted in USERS:
            user, created = User.objects.get_or_create(
                username=username, defaults={'first_name': first, 'last_name': last},
            )
            if created:
                user.set_password(PASSWORD)
                user.save()
            if group:
                user.groups.add(Group.objects.get_or_create(name=group)[0])
            if group == EDITORS:
                user.is_staff = True     # admin panelga kira olsin
                user.save()
                # muharrir admin panelda hamma narsani boshqara olishi uchun
                from django.contrib.auth.models import Permission
                user.user_permissions.set(Permission.objects.filter(content_type__app_label__in=['news_app', 'auth']))
            profile = user.profile
            profile.position, profile.is_trusted = position, trusted
            profile.save()
            users[username] = user

        categories = {name: Category.objects.get_or_create(name=name)[0] for name in CATEGORIES}

        created_count = 0
        now = timezone.now()
        for index, (title, category, tag_names, author, status) in enumerate(ARTICLES):
            if Article.objects.filter(title=title).exists():
                continue
            rnd = random.Random(index)
            content = '\n\n'.join(rnd.sample(PARAGRAPHS, len(PARAGRAPHS)))
            article = Article.objects.create(
                title=title,
                lead=LEAD.format(title=title),
                content=content,
                category=categories[category],
                source="Tashkilot matbuot xizmati (demo)",
                author=users[author],
                status=status,
                image=make_cover(index) if status != 'draft' else '',
                published_at=now - timezone.timedelta(hours=index * 7) if status == 'published' else None,
            )
            article.tags.set([Tag.objects.get_or_create(name=name)[0] for name in tag_names])
            if status == 'published':
                problems = publication_problems(article)
                assert not problems, (title, problems)
                Comment.objects.create(article=article, author=users['oquvchi'], text="Foydali ma'lumot, rahmat!")
            created_count += 1

        self.stdout.write(self.style.SUCCESS(f"{created_count} ta maqola yaratildi."))
        self.stdout.write(f"Kirish uchun (parol: {PASSWORD}): muharrir, dilnoza (ishonchli jurnalist), "
                          f"aziz (yangi jurnalist), oquvchi")
