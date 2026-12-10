from django.apps import AppConfig


class NewsAppConfig(AppConfig):
    name = 'news_app'
    verbose_name = 'Yangiliklar'

    def ready(self):
        from . import signals  # noqa: F401  (signal'larni ro'yxatdan o'tkazish)
