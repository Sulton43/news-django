from django import forms
from django.contrib.auth.forms import UserCreationForm
from django.contrib.auth.models import User

from . import rules
from .models import Article, Comment, Profile


class ArticleForm(forms.ModelForm):
    """Maqola yozish/tahrirlash formasi.

    Qoralama sifatida saqlash uchun faqat sarlavha shart. Qolipning qolgan
    qoidalari "Nashrga yuborish" bosilganda tekshiriladi (rules.py).
    """

    class Meta:
        model = Article
        fields = ['title', 'lead', 'content', 'category', 'tags', 'image', 'source']
        widgets = {
            'title': forms.TextInput(attrs={'placeholder': 'Aniq va qisqa sarlavha'}),
            'lead': forms.Textarea(attrs={'rows': 3, 'placeholder': "Maqolaning asosiy mazmuni 1–2 jumlada"}),
            'content': forms.Textarea(attrs={'rows': 14}),
            'source': forms.TextInput(attrs={'placeholder': "Masalan: Vazirlik matbuot xizmati"}),
            'tags': forms.CheckboxSelectMultiple,
        }
        help_texts = {
            'title': f'{rules.TITLE_MIN}–{rules.TITLE_MAX} belgi',
            'lead': f'{rules.LEAD_MIN}–{rules.LEAD_MAX} belgi',
            'content': f'Kamida {rules.CONTENT_MIN_WORDS} so\'z',
            'image': f'Kamida {rules.IMAGE_MIN_WIDTH}×{rules.IMAGE_MIN_HEIGHT} piksel',
        }

    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)
        for name, field in self.fields.items():
            if name == 'tags':
                continue
            css = 'form-select' if name == 'category' else 'form-control'
            field.widget.attrs.setdefault('class', css)


class CommentForm(forms.ModelForm):
    class Meta:
        model = Comment
        fields = ['text']
        labels = {'text': ''}
        widgets = {
            'text': forms.Textarea(attrs={'rows': 3, 'class': 'form-control', 'placeholder': 'Fikringizni yozing...'}),
        }


class ReaderRegistrationForm(UserCreationForm):
    """Ochiq ro'yxatdan o'tish faqat o'quvchilar uchun.
    Jurnalistlarni muharrir admin paneli orqali qo'shadi."""

    class Meta(UserCreationForm.Meta):
        model = User
        fields = ['username', 'first_name', 'last_name']

    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)
        for field in self.fields.values():
            field.widget.attrs.setdefault('class', 'form-control')


class UserNameForm(forms.ModelForm):
    class Meta:
        model = User
        fields = ['first_name', 'last_name']
        widgets = {
            'first_name': forms.TextInput(attrs={'class': 'form-control'}),
            'last_name': forms.TextInput(attrs={'class': 'form-control'}),
        }


class ProfileForm(forms.ModelForm):
    class Meta:
        model = Profile
        fields = ['position', 'bio', 'avatar', 'location']
        widgets = {
            'position': forms.TextInput(attrs={'class': 'form-control'}),
            'bio': forms.Textarea(attrs={'rows': 4, 'class': 'form-control'}),
            'avatar': forms.ClearableFileInput(attrs={'class': 'form-control'}),
            'location': forms.TextInput(attrs={'class': 'form-control'}),
        }


class RejectForm(forms.Form):
    note = forms.CharField(
        label='Sabab', widget=forms.Textarea(attrs={'rows': 3, 'class': 'form-control'}),
    )
