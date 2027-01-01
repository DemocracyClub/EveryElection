"""Filename used when archiving a notice of election."""

import os
import urllib.parse

# Extensions the S3 storage can tell apart from the PDF fallback.
_DOCUMENT_EXTENSIONS = (
    ".pdf",
    ".doc",
    ".docx",
    ".odt",
    ".rtf",
)


def _document_extension(name):
    suffix = os.path.splitext(name)[1].lower()
    if suffix in _DOCUMENT_EXTENSIONS:
        return suffix
    return ""


def notice_filename(url):
    """Last path segment, without the query string.

    Some council links hide the real file in the query, for example
    ``download.cfm?doc=notice.docx``. The storage then guesses PDF.
    If the path has no document extension, use one found in the query.
    """
    parsed = urllib.parse.urlparse(url)
    name = os.path.basename(parsed.path)
    if not name:
        name = "Notice_of_Election"
    if _document_extension(name):
        return name
    for _, value in urllib.parse.parse_qsl(parsed.query):
        extension = _document_extension(os.path.basename(value))
        if extension:
            stem = os.path.splitext(name)[0] or "Notice_of_Election"
            return stem + extension
    return name
