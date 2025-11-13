from django import forms


class YouTubeLinkForm(forms.Form):
    youtube_url = forms.URLField(
        label="Paste YouTube Video URL",
        help_text="Example: https://www.youtube.com/watch?v=...",
        widget=forms.URLInput(
            attrs={
                "placeholder": "https://www.youtube.com/watch?v=...",
                "autofocus": True,
            }
        ),
    )

