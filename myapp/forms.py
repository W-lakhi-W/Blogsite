from django import forms

from .models import BlogPost


class BlogPostEditForm(forms.ModelForm):
    blog_heading = forms.CharField(
        label='Story title',
        min_length=10,
        max_length=150,
        widget=forms.TextInput(attrs={'class': 'form-control'}),
    )
    image = forms.ImageField(
        label='Cover image',
        required=False,
        widget=forms.ClearableFileInput(
            attrs={
                'class': 'form-control',
                'accept': 'image/*',
                'data-image-preview': '#edit-blog-preview',
            }
        ),
    )
    blog_content = forms.CharField(
        label='Your story',
        min_length=500,
        max_length=2000,
        widget=forms.Textarea(attrs={'class': 'form-control', 'rows': 10}),
    )

    class Meta:
        model = BlogPost
        fields = ('blog_heading', 'image', 'blog_content')
