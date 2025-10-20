# -*- coding: utf-8 -*-
__license__ = 'GPL v3'
__copyright__ = '2025 Massimo Savazzi'
__my_version__ = "1.1.0"

"""
PBook Importer — reads .pbook files formatted as TOML/INI using configparser.
"""

import configparser
from calibre.customize import FileTypePlugin
from calibre.ebooks.metadata import title_sort


class PBookEbookImporter(FileTypePlugin):
    name = "PBook Importer"
    description = "Import .pbook files reading their metadata using configparser (TOML-like structure)."
    supported_platforms = ['windows', 'osx', 'linux']
    version = (1, 1, 0)
    author = 'Massimo Savazzi'
    minimum_calibre_version = (6, 8, 0)
    file_types = {'pbook'}
    ebook = True
    on_postimport = True

    def postimport(self, book_id, book_format, db):
        # Locate the imported file
        path = db.format_path(book_id, book_format.upper(), index_is_id=True)
        if not path:
            return

        config = configparser.ConfigParser()
        try:
            # Try reading the file as UTF-8 first
            config.read(path, encoding='utf-8')
        except Exception:
            # Fallback in case encoding fails
            config.read(path, encoding='latin-1')

        # Check if the configuration has a [metadata] section
        if 'metadata' not in config:
            return

        meta = config['metadata']

        # Parse metadata fields
        title = meta.get('title')
        authors = [a.strip() for a in meta.get('author', '').replace(';', ',').split(',') if a.strip()] or None
        publisher = meta.get('publisher')
        source = meta.get('source')
        tags = [t.strip() for t in meta.get('tag', '').split(',') if t.strip()] or None
        language = [meta.get('language')] if meta.get('language') else None

        identifiers = {}
        if meta.get('isbn'):
            identifiers['isbn'] = meta.get('isbn').replace('-', '').strip()

        # Apply metadata updates to the Calibre database
        if authors:
            db.set_authors(book_id, authors, notify=True)

        if title:
            db.set_title(book_id, title, notify=True)
            lang_code = language[0] if language else None
            sort_title = title_sort(title, None, lang=lang_code)
            db.set_title_sort(book_id, sort_title, notify=True)

        if publisher:
            db.set_publisher(book_id, publisher, notify=True)

        if source:
            db.set_tags(book_id, [source], notify=True)

        if tags:
            db.set_tags(book_id, tags, notify=True)

        if language:
            db.set_languages(book_id, language, notify=True)

        if identifiers:
            db.set_identifiers(book_id, identifiers, notify=True)
