# -*- coding: utf-8 -*-
__license__ = 'GPL v3'
__copyright__ = '2025 Massimo Savazzi'

import configparser
import os
import re
from datetime import datetime, timezone
from html import escape
from pathlib import Path

from calibre.customize import MetadataReaderPlugin
from calibre.customize.conversion import InputFormatPlugin
from calibre.ebooks.metadata import check_isbn
from calibre.ebooks.metadata.book.base import Metadata
from calibre.ebooks.metadata.opf2 import OPFCreator
from calibre.utils.date import UNDEFINED_DATE, parse_date
from calibre.utils.localization import canonicalize_lang


def decode_pbook(data):
    try:
        return data.decode('utf-8-sig')
    except UnicodeDecodeError:
        return data.decode('latin-1')


def split_values(value, pattern):
    return list(dict.fromkeys(part.strip() for part in re.split(pattern, value) if part.strip()))


def read_metadata(text):
    # Accept literal percentages from older files and doubled ones from ConfigParser exports.
    config = configparser.ConfigParser(interpolation=None)
    config.read_string(text)
    if not config.has_section('metadata'):
        raise ValueError('PBOOK: missing [metadata] section')

    section = config['metadata']

    def value(key):
        return section.get(key, '').strip().replace('%%', '%')

    authors = split_values(value('author'), r'[,;]|\s+&\s+')
    mi = Metadata(value('title') or None, authors or None)
    publisher = value('publisher')
    if publisher and publisher.casefold() != 'unknown':
        mi.publisher = publisher
    language = canonicalize_lang(value('language'))
    if language and language != 'und':
        mi.languages = [language]
    isbn = check_isbn(value('isbn'))
    if isbn and (len(isbn) == 10 or isbn.startswith(('978', '979'))):
        mi.set_identifier('isbn', isbn)
    tags = split_values(value('tag'), r'[,;]')
    if not any(tag.casefold() == 'physical' for tag in tags):
        tags.insert(0, 'Physical')
    source = value('source')
    if source and source.casefold() not in {tag.casefold() for tag in tags}:
        tags.append(source)
    mi.tags = tags
    date = value('publication_date')
    if date:
        try:
            # Give year-only dates a stable month and day.
            # A publication date is a calendar date, including when the source
            # represents it as a local midnight with a numeric timezone offset.
            if re.match(r'^\d{4}-\d{2}-\d{2}[T ]', date):
                date = date[:10]
            parsed = parse_date(date, assume_utc=True, default=datetime(2000, 1, 1, tzinfo=timezone.utc))
            if parsed > UNDEFINED_DATE:
                mi.pubdate = parsed
        except (ValueError, OverflowError):
            pass
    return mi


class PBookImporter(InputFormatPlugin, MetadataReaderPlugin):
    name = 'PBook Importer'
    description = 'Read metadata and view records for physical books in PBOOK format.'
    author = 'Massimo Savazzi'
    version = (1, 2, 1)
    minimum_calibre_version = (6, 8, 0)
    file_types = {'pbook'}
    commit_name = 'pbook_input'

    def initialize(self):
        # Folder import, file filters and the viewer preferences consult this list.
        from calibre.ebooks import BOOK_EXTENSIONS

        if 'pbook' not in BOOK_EXTENSIONS:
            BOOK_EXTENSIONS.append('pbook')

        from calibre.constants import isworker
        from calibre.utils.config import JSONConfig

        # The viewer setting belongs to this Calibre profile. Remember the
        # initial setup so a later change in Preferences survives restarts.
        if isworker:
            return
        state = JSONConfig('plugins/pbook_import')
        if state.get('internal_viewer_configured', False):
            return

        from calibre.gui2 import config

        formats = config['internally_viewed_formats']
        if 'PBOOK' not in formats:
            config['internally_viewed_formats'] = [*formats, 'PBOOK']
        state['internal_viewer_configured'] = True

    def get_metadata(self, stream, type):
        return read_metadata(decode_pbook(stream.read()))

    def convert(self, stream, options, file_ext, log, accelerators):
        text = decode_pbook(stream.read())
        try:
            mi = read_metadata(text)
        except (ValueError, configparser.Error):
            # Keep malformed files readable in the viewer.
            mi = Metadata('PBOOK', None)

        # The viewer renders the file that was opened. Calibre makes its own
        # temporary copy of this HTML and OPF, without changing the PBOOK.
        title = escape(mi.title or 'PBOOK')
        Path('pbook.xhtml').write_text(
            '<?xml version="1.0" encoding="UTF-8"?>\n'
            '<html xmlns="http://www.w3.org/1999/xhtml">'
            f'<head><title>{title}</title></head><body>'
            f'<h1>{title}</h1><pre style="white-space: pre-wrap">{escape(text)}</pre>'
            '</body></html>',
            encoding='utf-8',
        )
        opf = OPFCreator(os.getcwd(), mi)
        opf.create_manifest([('pbook.xhtml', 'application/xhtml+xml')])
        opf.create_spine(['pbook.xhtml'])
        with open('pbook.opf', 'wb') as stream:
            opf.render(stream)
        return os.path.abspath('pbook.opf')
