"""Decode visual artifacts and expose their original pixels without inventing claims."""

from html import escape
from io import BytesIO

from PIL import Image, UnidentifiedImageError


EXTRACTION_ERROR = 'Visual interpretation is unavailable in this runtime; upload a text or spreadsheet source that states the needed facts.'
METHOD = 'Pillow image decode; visual interpretation unavailable'


def is_image(filename):
    return filename.lower().endswith(('.png', '.jpg', '.jpeg'))


def decode(filename, content):
    expected = 'PNG' if filename.lower().endswith('.png') else 'JPEG'
    try:
        with Image.open(BytesIO(content)) as image:
            if image.format != expected or image.width * image.height > 10_000_000:
                raise ValueError('Invalid image format or dimensions')
            width, height = image.size
            image.load()
    except (UnidentifiedImageError, OSError, ValueError, Image.DecompressionBombError) as exc:
        raise ValueError('Upload a readable PNG or JPEG image') from exc
    return width, height


def region_html(version_id, width, height, filename):
    url = f'/api/source-versions/{version_id}/file'
    return (f'<!doctype html><html lang="en"><meta charset="utf-8">'
            f'<title>Image region</title><body><h1>{escape(filename)}</h1>'
            f'<p>Whole image: {width} × {height} pixels. {escape(EXTRACTION_ERROR)}</p>'
            f'<img src="{url}" alt="Original uploaded image" '
            f'style="max-width:100%;height:auto"></body></html>').encode()
