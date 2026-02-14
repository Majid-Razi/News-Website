from django import forms
from .models import User, Category, Article, Comment

class RegisterForm(forms.ModelForm):
    password = forms.CharField(widget=forms.PasswordInput)
    avatar = forms.ImageField(required=False)

    class Meta:
        model = User
        fields = ['full_name', 'username','email','role', 'password', 'avatar']


    def save(self, commit=True):
        user = super().save(commit=False)
        user.set_password(self.cleaned_data['password'])  # رمز هش می‌شود
        if commit:
            user.save()
        return user

class CategoryForm(forms.ModelForm):
    class Meta:
        model = Category
        fields= "__all__"

class ArticleForm(forms.ModelForm):
    class Meta:
        model = Article
        fields= "__all__"

class CommentForm(forms.ModelForm):
    class Meta:
        model = Comment
        fields= "__all__"

