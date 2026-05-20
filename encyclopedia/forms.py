from django import forms
from django.contrib.auth.models import User
from django.contrib.auth.forms import UserCreationForm
from .models import Article, Category

class RegistrationForm(UserCreationForm):
    email = forms.EmailField(required=True, label="Електронна пошта")

    class Meta(UserCreationForm.Meta):
        fields = UserCreationForm.Meta.fields + ('email',)

class ArticleForm(forms.ModelForm):
    class Meta:
        model = Article
        fields = ['title', 'categories', 'image', 'audio', 'audio_title', 'content']
        widgets = {
            'title': forms.TextInput(attrs={'class': 'form-input', 'placeholder': 'Введіть заголовок статті...'}),
            'categories': forms.CheckboxSelectMultiple(), 
            'image': forms.FileInput(attrs={'id': 'mediaInput', 'style': 'display: none;'}),
            'content': forms.Textarea(attrs={'class': 'editor-body', 'placeholder': 'Почніть писати статтю тут...'}),
            'audio': forms.FileInput(attrs={'class': 'form-input', 'accept': 'audio/*'}),
            'audio_title': forms.TextInput(attrs={'class': 'form-input', 'placeholder': 'Прикріплений аудіозапис'}),
        }