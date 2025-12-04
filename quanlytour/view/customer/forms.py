import re

from django import forms
from django.contrib.auth.hashers import check_password

from ...models import NguoiDung


class CustomerProfileForm(forms.ModelForm):
    ho_va_ten = forms.CharField(
        label="Họ và tên",
        max_length=100,
        widget=forms.TextInput(
            attrs={
                "class": "form-control account-input",
                "placeholder": "Nhập họ và tên đầy đủ",
                "autocomplete": "name",
            }
        ),
    )
    email = forms.EmailField(
        label="Email",
        widget=forms.EmailInput(
            attrs={
                "class": "form-control account-input",
                "placeholder": "Ví dụ: ban@example.com",
                "autocomplete": "email",
            }
        ),
    )
    so_dien_thoai = forms.CharField(
        label="Số điện thoại",
        required=False,
        widget=forms.TextInput(
            attrs={
                "class": "form-control account-input",
                "placeholder": "Ví dụ: 0987654321",
                "autocomplete": "tel",
                "inputmode": "numeric",
            }
        ),
    )

    class Meta:
        model = NguoiDung
        fields = ["ho_va_ten", "email", "so_dien_thoai"]

    def clean_ho_va_ten(self):
        ho_va_ten = self.cleaned_data.get("ho_va_ten", "").strip()
        if len(ho_va_ten) < 3:
            raise forms.ValidationError("Họ và tên phải có ít nhất 3 ký tự.")
        return ho_va_ten

    def clean_email(self):
        email = self.cleaned_data.get("email", "").strip().lower()
        if (
            NguoiDung.objects.exclude(pk=self.instance.pk)
            .filter(email__iexact=email)
            .exists()
        ):
            raise forms.ValidationError("Email đã được sử dụng bởi tài khoản khác.")
        return email

    def clean_so_dien_thoai(self):
        so_dien_thoai = (self.cleaned_data.get("so_dien_thoai") or "").strip()
        if not so_dien_thoai:
            return ""

        normalized = re.sub(r"\D", "", so_dien_thoai)
        if len(normalized) < 9 or len(normalized) > 11:
            raise forms.ValidationError("Số điện thoại phải gồm 9-11 chữ số.")
        if not normalized.startswith("0"):
            raise forms.ValidationError("Số điện thoại phải bắt đầu bằng số 0.")
        return normalized


class CustomerPasswordChangeForm(forms.Form):
    old_password = forms.CharField(
        label="Mật khẩu hiện tại",
        widget=forms.PasswordInput(
            attrs={
                "class": "form-control account-input",
                "placeholder": "Nhập mật khẩu đang sử dụng",
                "autocomplete": "current-password",
            }
        ),
    )
    new_password = forms.CharField(
        label="Mật khẩu mới",
        widget=forms.PasswordInput(
            attrs={
                "class": "form-control account-input",
                "placeholder": "Ít nhất 8 ký tự, bao gồm chữ và số",
                "autocomplete": "new-password",
            }
        ),
    )
    confirm_password = forms.CharField(
        label="Xác nhận mật khẩu",
        widget=forms.PasswordInput(
            attrs={
                "class": "form-control account-input",
                "placeholder": "Nhập lại mật khẩu mới",
                "autocomplete": "new-password",
            }
        ),
    )

    def __init__(self, user: NguoiDung, *args, **kwargs):
        self.user = user
        super().__init__(*args, **kwargs)

    def clean_old_password(self):
        old_password = self.cleaned_data.get("old_password", "")
        if not check_password(old_password, self.user.mat_khau_hash):
            raise forms.ValidationError("Mật khẩu hiện tại không chính xác.")
        return old_password

    def clean_new_password(self):
        new_password = self.cleaned_data.get("new_password", "")
        if len(new_password) < 8:
            raise forms.ValidationError("Mật khẩu mới phải có ít nhất 8 ký tự.")
        if not re.search(r"[A-Za-z]", new_password) or not re.search(r"\d", new_password):
            raise forms.ValidationError("Mật khẩu mới cần có cả chữ cái và chữ số.")
        return new_password

    def clean(self):
        cleaned_data = super().clean()
        new_password = cleaned_data.get("new_password")
        confirm_password = cleaned_data.get("confirm_password")
        old_password = cleaned_data.get("old_password")

        if new_password and confirm_password and new_password != confirm_password:
            self.add_error("confirm_password", "Xác nhận mật khẩu chưa trùng khớp.")

        if new_password and old_password and new_password == old_password:
            self.add_error("new_password", "Mật khẩu mới không được trùng với mật khẩu hiện tại.")

        return cleaned_data
