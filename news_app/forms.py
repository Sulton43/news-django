from django import forms


class ArticleForm(forms.Form):
    title = forms.CharField(label='Title', max_length=3, required=True)
    content = forms.CharField(label='Content', widget=forms.Textarea, max_length=1000, required=True)
    published_date = forms.DateTimeField(label='Published Date', required=False, widget=forms.DateTimeInput(attrs={'type': 'datetime-local'}))