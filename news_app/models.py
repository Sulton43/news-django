from django.conf import settings
from django.db import models
from django.urls import reverse
from django.utils import timezone


class Category(models.Model):
    name = models.CharField(max_length=50, unique=True)

    class Meta:
        ordering = ['name']
        verbose_name = 'Kategoriya'
        verbose_name_plural = 'Kategoriyalar'

    def __str__(self):
        return self.name

    def get_absolute_url(self):
        return reverse('category_detail', args=[self.pk])


class Tag(models.Model):
    name = models.CharField(max_length=50, unique=True)

    class Meta:
        ordering = ['name']
        verbose_name = 'Teg'
        verbose_name_plural = 'Teglar'

    def __str__(self):
        return self.name


class PublishedManager(models.Manager):
    """Article.published — faqat nashr etilgan maqolalar."""

    def get_queryset(self):
        return super().get_queryset().filter(status=Article.Status.PUBLISHED)


class Article(models.Model):
    class Status(models.TextChoices):
        DRAFT = 'draft', 'Qoralama'
        REVIEW = 'review', 'Tekshiruvda'
        PUBLISHED = 'published', 'Nashr etilgan'
        REJECTED = 'rejected', 'Rad etilgan'

    title = models.CharField('Sarlavha', max_length=200)
    lead = models.TextField('Lid (qisqa mazmun)', blank=True)
    content = models.TextField('Matn', blank=True)
    category = models.ForeignKey(
        Category, on_delete=models.SET_NULL, null=True, blank=True,
        related_name='articles', verbose_name='Kategoriya',
    )
    tags = models.ManyToManyField(Tag, blank=True, related_name='articles', verbose_name='Teglar')
    image = models.ImageField('Muqova rasmi', upload_to='articles/%Y/%m/', blank=True)
    source = models.CharField('Manba', max_length=255, blank=True)
    author = models.ForeignKey(
        settings.AUTH_USER_MODEL, on_delete=models.CASCADE, null=True,
        related_name='articles', verbose_name='Muallif',
    )
    status = models.CharField('Holat', max_length=20, choices=Status.choices, default=Status.DRAFT)
    editor_note = models.TextField('Muharrir izohi', blank=True)
    created_at = models.DateTimeField('Yaratilgan', auto_now_add=True)
    updated_at = models.DateTimeField('Yangilangan', auto_now=True)
    published_at = models.DateTimeField('Nashr etilgan', null=True, blank=True)

    objects = models.Manager()
    published = PublishedManager()

    class Meta:
        ordering = ['-published_at', '-created_at']
        verbose_name = 'Maqola'
        verbose_name_plural = 'Maqolalar'

    def __str__(self):
        return self.title

    def get_absolute_url(self):
        return reverse('article_detail', args=[self.pk])

    @property
    def word_count(self):
        return len(self.content.split())

    @property
    def reading_minutes(self):
        # o'rtacha 200 so'z / daqiqa
        return max(1, round(self.word_count / 200))

    @property
    def is_published(self):
        return self.status == self.Status.PUBLISHED

    def publish(self):
        self.status = self.Status.PUBLISHED
        self.editor_note = ''
        if self.published_at is None:
            self.published_at = timezone.now()


class Profile(models.Model):
    user = models.OneToOneField(settings.AUTH_USER_MODEL, on_delete=models.CASCADE, related_name='profile')
    position = models.CharField('Lavozim', max_length=100, blank=True, help_text="Masalan: Iqtisodiyot muxbiri")
    bio = models.TextField('Qisqacha', blank=True)
    avatar = models.ImageField('Rasm', upload_to='avatars/', blank=True)
    location = models.CharField('Manzil', max_length=100, blank=True)
    birth_date = models.DateField("Tug'ilgan sana", blank=True, null=True)
    is_trusted = models.BooleanField(
        'Ishonchli jurnalist', default=False,
        help_text="Belgilansa, qolipdan o'tgan maqolalari muharrir tasdig'isiz darhol nashr etiladi.",
    )

    class Meta:
        verbose_name = 'Profil'
        verbose_name_plural = 'Profillar'

    def __str__(self):
        return self.user.username


class Comment(models.Model):
    article = models.ForeignKey(Article, on_delete=models.CASCADE, related_name='comments')
    author = models.ForeignKey(settings.AUTH_USER_MODEL, on_delete=models.CASCADE, related_name='comments')
    text = models.TextField('Izoh', max_length=1000)
    created_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        ordering = ['created_at']
        verbose_name = 'Izoh'
        verbose_name_plural = 'Izohlar'

    def __str__(self):
        return f'{self.author} → {self.article}'
