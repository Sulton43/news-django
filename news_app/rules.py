"""Nashr qolipi: maqola e'lon qilinishi uchun bajarilishi shart bo'lgan qoidalar.

Qolip maqolaning SHAKLINI tekshiradi (mazmunini emas). Mazmunni yangi
jurnalistlar uchun muharrir tekshiradi.
"""
import re

TITLE_MIN, TITLE_MAX = 10, 120
LEAD_MIN, LEAD_MAX = 100, 300
CONTENT_MIN_WORDS = 100
IMAGE_MIN_WIDTH = 600
IMAGE_MIN_HEIGHT = 300


def _is_shouting(text):
    letters = [ch for ch in text if ch.isalpha()]
    return len(letters) >= 5 and all(ch.isupper() for ch in letters)


def publication_problems(article):
    """Qolipga mos kelmagan joylar ro'yxati. Bo'sh ro'yxat = nashrga tayyor."""
    problems = []

    title = article.title.strip()
    if not TITLE_MIN <= len(title) <= TITLE_MAX:
        problems.append(f"Sarlavha {TITLE_MIN}–{TITLE_MAX} belgi bo'lishi kerak (hozir {len(title)}).")
    if _is_shouting(title):
        problems.append("Sarlavha to'liq katta harflarda yozilmasin.")
    if re.search(r'[!?]{2,}', title):
        problems.append("Sarlavhada \"!!!\" yoki \"???\" ishlatilmasin.")

    lead = article.lead.strip()
    if not LEAD_MIN <= len(lead) <= LEAD_MAX:
        problems.append(f"Lid {LEAD_MIN}–{LEAD_MAX} belgi bo'lishi kerak (hozir {len(lead)}).")

    if article.word_count < CONTENT_MIN_WORDS:
        problems.append(f"Matn kamida {CONTENT_MIN_WORDS} so'z bo'lishi kerak (hozir {article.word_count}).")

    if article.category_id is None:
        problems.append("Kategoriya tanlanmagan.")

    if article.pk is None or not article.tags.exists():
        problems.append("Kamida bitta teg qo'shing.")

    if not article.source.strip():
        problems.append("Manba ko'rsatilmagan (ma'lumot qayerdan olingan?).")

    if not article.image:
        problems.append("Muqova rasmi yuklanmagan.")
    else:
        try:
            width, height = article.image.width, article.image.height
        except (FileNotFoundError, ValueError, OSError):
            problems.append("Muqova rasmini o'qib bo'lmadi, qayta yuklang.")
        else:
            if width < IMAGE_MIN_WIDTH or height < IMAGE_MIN_HEIGHT:
                problems.append(
                    f"Rasm kamida {IMAGE_MIN_WIDTH}×{IMAGE_MIN_HEIGHT} piksel bo'lsin (hozir {width}×{height})."
                )

    return problems
