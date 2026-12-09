from django import forms
from news_app.models import Tag

class ArticleForm(forms.Form):
    title = forms.CharField(
        label='Title',
        max_length=100,
        required=True,
        widget=forms.TextInput(attrs={'class': 'form-control mb-3 mt-3 border-2 border-secondary', 'placeholder': 'Maqola sarlavhasi'}),
    )
    content = forms.CharField(
        label='Content',
        max_length=1000,
        required=True,
        widget=forms.Textarea(attrs={'class': 'form-control mb-3 mt-3 border-2 border-secondary', 'placeholder': 'Maqola tarkibi'}),
    )
    published_date = forms.DateTimeField(
        label='Published Date',
        required=False,
        widget=forms.DateTimeInput(attrs={'class': 'form-control mb-3 mt-3 border-2 border-secondary', 'placeholder': 'Maqola chop etilgan sana'}),
    )
    tags = forms.ModelMultipleChoiceField(
        label='Tags',
        queryset=Tag.objects.all(),
        required=False,
        widget=forms.CheckboxSelectMultiple,
        
    )
    image = forms.ImageField(
        label='Image',
        required=False,
        widget=forms.ClearableFileInput(attrs={'class': 'form-control mb-3 mt-3 border-2 border-secondary'}),
    )