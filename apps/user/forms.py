from django import forms
from django.contrib.auth import get_user_model

User = get_user_model()


class RegisterForm(forms.Form):
    username = forms.CharField(min_length=4)
    email = forms.EmailField()
    password = forms.CharField(min_length=6, widget=forms.PasswordInput)
    confirm_password = forms.CharField(min_length=6, widget=forms.PasswordInput)

    def clean_username(self):
        username = self.cleaned_data.get("username")
        if User.objects.filter(username=username).exists():
            raise forms.ValidationError("Username already exists.")
        return username

    def clean_email(self):
        email = self.cleaned_data.get("email")
        if User.objects.filter(email=email).exists():
            raise forms.ValidationError("Email already exists.")
        return email

    def clean(self):
        cleaned_data = super().clean()
        password = cleaned_data.get("password")
        confirm_password = cleaned_data.get("confirm_password")

        if password and confirm_password and password != confirm_password:
            raise forms.ValidationError("Passwords do not match.")

        return cleaned_data

    def save(self):
        confirm_password = self.cleaned_data.pop('confirm_password')
        user = User.objects.create_user(**self.cleaned_data)
        return user


class LoginForm(forms.Form):
    account = forms.CharField(min_length=4, help_text="Enter your username or email")
    password = forms.CharField(min_length=6, widget=forms.PasswordInput)

    def clean(self):
        cleaned_data = super().clean()
        account = cleaned_data.get("account")
        password = cleaned_data.get("password")

        # 检查用户名是否存在
        user = User.objects.filter(username=account).first()
        # 如果用户名不存在，再检查邮箱是否存在
        if not user:
            user = User.objects.filter(email=account).first()
            if not user:
                raise forms.ValidationError("账号不存在")

        # 检查密码是否正确
        if not user.check_password(password):
            raise forms.ValidationError("密码错误")

        # 账号激活状态
        if not user.is_active:
            raise forms.ValidationError("账号未激活")

        self.user = user
        return cleaned_data
