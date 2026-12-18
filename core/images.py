"""Web-ready versions of uploaded photos (hero slides and services, see WebCopiesMixin in core/models.py).

An admin can upload any JPEG, PNG or WebP photo; the site serves WebP copies at fixed widths, like the hand-made
files in static/images/ (e.g. hero-villa-960.webp and hero-villa-1920.webp).
"""
from io import BytesIO

from django.core.exceptions import ValidationError
from django.core.files.base import ContentFile
from PIL import Image, ImageOps

MAX_UPLOAD_MB = 15


def webp_copy(source, width):
    """A WebP copy of an image file, at most `width` pixels wide (never enlarged), rotated per its EXIF data."""
    source.open('rb')
    source.seek(0)
    data = source.read()
    source.close()   # never keep the file open (Windows cannot delete or replace an open file)
    with Image.open(BytesIO(data)) as image:
        image = ImageOps.exif_transpose(image)
        if image.mode not in ('RGB', 'RGBA'):
            image = image.convert('RGB')
        if image.width > width:
            image = image.resize((width, round(image.height * width / image.width)), Image.Resampling.LANCZOS)
        buffer = BytesIO()
        image.save(buffer, 'WEBP', quality=80, method=6)
    return ContentFile(buffer.getvalue())


class PhotoValidator:
    """Refuse very large files, and photos too narrow or not landscape (used by the model photo fields)."""

    def __init__(self, min_width):
        self.min_width = min_width

    def __call__(self, file):
        if file.size > MAX_UPLOAD_MB * 1024 * 1024:
            raise ValidationError(f'Please upload a photo smaller than {MAX_UPLOAD_MB} MB.')
        file.seek(0)
        with Image.open(file) as image:
            width, height = ImageOps.exif_transpose(image).size
        file.seek(0)
        if width < self.min_width:
            raise ValidationError(f'This photo is {width} px wide. Please upload one at least {self.min_width} px wide.')
        if width < height:
            raise ValidationError('Please upload a landscape (wide) photo.')

    def __eq__(self, other):   # lets migrations compare validators
        return isinstance(other, PhotoValidator) and other.min_width == self.min_width

    def deconstruct(self):
        return ('core.images.PhotoValidator', (self.min_width,), {})


# Hero photos fill the screen (1920 px copies); service photos fill a card or half the page (1200 px copies).
validate_hero_photo = PhotoValidator(1200)
validate_service_photo = PhotoValidator(800)
