from django.conf import settings

from .models import Category
from .permissions import is_editor, is_journalist


def site_context(request):
    """Har bir shablonga navbar uchun kerakli ma'lumotlarni beradi."""
    user = request.user
    return {
        'brand_name': settings.SITE_NAME,
        'nav_categories': Category.objects.all(),
        'user_is_journalist': is_journalist(user),
        'user_is_editor': is_editor(user),
    }
