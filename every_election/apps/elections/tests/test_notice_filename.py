"""A notice URL with the extension in the query must not be stored as PDF."""

import importlib.util
import mimetypes
from pathlib import Path


def _filename():
    path = Path(__file__).resolve().parents[1] / "notice_filename.py"
    spec = importlib.util.spec_from_file_location("notice_filename", path)
    module = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(module)
    return module.notice_filename


def test_docx_hidden_in_the_query_keeps_its_extension():
    url = (
        "https://www.arun.gov.uk/download.cfm"
        "?doc=docm93jijm4n11154.docx&ver=11125"
    )
    name = _filename()(url)
    assert name == "download.docx"
    guessed, _encoding = mimetypes.guess_type(name)
    assert guessed != "application/pdf"


def test_pdf_query_string_is_not_part_of_the_name():
    url = (
        "https://www.peterborough.gov.uk/upload/"
        "NoticeOfElection-ParkWard.pdf?inline=true"
    )
    assert _filename()(url) == "NoticeOfElection-ParkWard.pdf"


def test_extensionless_download_is_left_alone():
    url = "https://council.example/download/12345"
    assert _filename()(url) == "12345"


def test_empty_path_uses_the_default_name():
    assert _filename()("https://council.example/notices/") == (
        "Notice_of_Election"
    )


if __name__ == "__main__":
    test_docx_hidden_in_the_query_keeps_its_extension()
    test_pdf_query_string_is_not_part_of_the_name()
    test_extensionless_download_is_left_alone()
    test_empty_path_uses_the_default_name()
    print("notice_filename checks passed")
