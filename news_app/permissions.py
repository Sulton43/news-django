"""Rollar: kim nima qila oladi.

- O'quvchi: oddiy ro'yxatdan o'tgan foydalanuvchi (izoh yoza oladi).
- Jurnalist: "Journalists" guruhida. Maqola yozadi.
- Muharrir: "Editors" guruhida yoki superuser. Maqolalarni tasdiqlaydi.
"""
JOURNALISTS = 'Journalists'
EDITORS = 'Editors'


def is_editor(user):
    if not user.is_authenticated:
        return False
    return user.is_superuser or user.groups.filter(name=EDITORS).exists()


def is_journalist(user):
    if not user.is_authenticated:
        return False
    return is_editor(user) or user.groups.filter(name=JOURNALISTS).exists()


def is_trusted(user):
    """Ishonchli jurnalist yoki muharrir maqolani o'zi nashr qila oladi."""
    if is_editor(user):
        return True
    profile = getattr(user, 'profile', None)
    return bool(profile and profile.is_trusted)


def can_view(user, article):
    if article.is_published:
        return True
    return is_editor(user) or (user.is_authenticated and article.author_id == user.id)


def can_edit(user, article):
    return is_editor(user) or (is_journalist(user) and article.author_id == user.id)


def can_delete(user, article):
    # Nashr etilgan maqolani faqat muharrir o'chiradi
    if is_editor(user):
        return True
    return can_edit(user, article) and not article.is_published
