# -*- coding: utf-8 -*-
__license__   = 'GPL v3'
__copyright__ = '2025 Massimo Savazzi'
__my_version__ = "1.0.0" 

"""
PBook Importer with line-by-line debug
"""

from calibre.customize import FileTypePlugin
from calibre.ebooks.metadata import title_sort

class PBookEbookImporter(FileTypePlugin):
    name = "PBook Importer"
    description = "Import .pbook files reading the Metadata and updating it accordingly."
    supported_platforms = ['windows', 'osx', 'linux']
    version = (1, 0, 0)
    author = 'Massimo Savazzi'
    minimum_calibre_version = (6, 8, 0)

    file_types = set(['pbook'])
    ebook = True
    on_postimport = True

    def postimport(self, book_id, book_format, db):
        #print(f"[DEBUG] postimport called for book_id={book_id}, format={book_format}")

        path = db.format_path(book_id, book_format.upper(), index_is_id=True)
        #print(f"[DEBUG] Book path resolved: {path}")
        if not path:
            #print("[DEBUG] No path found, exiting postimport")
            return

        meta = {}
        in_meta = False
        try:
            #print("[DEBUG] Attempting to open file with UTF-8")
            with open(path, 'r', encoding='utf-8') as f:
                lines = f.readlines()
        except Exception:
            #print("[DEBUG] UTF-8 failed, trying latin-1")
            with open(path, 'r', encoding='latin-1') as f:
                lines = f.readlines()

        #print(f"[DEBUG] Total lines read: {len(lines)}")
        for line in lines:
            line = line.strip()
            if line.lower() == '[metadata]':
                in_meta = True
                #print("[DEBUG] [metadata] section found")
                continue
            if in_meta and line.startswith('['):
                #print(f"[DEBUG] End of metadata section at line: {line}")
                break
            if in_meta and '=' in line:
                k, v = line.split('=', 1)
                meta[k.strip().lower()] = v.strip()
                #print(f"[DEBUG] Parsed metadata: {k.strip().lower()} = {v.strip()}")

        title = meta.get('title')
        authors = [a.strip() for a in meta.get('author', '').replace(';', ',').split(',') if a.strip()] or None
        publisher = meta.get('publisher')
        source = meta.get('source')
        tags = [t.strip() for t in meta.get('tag', '').split(',') if t.strip()] or None
        language = [meta.get('language')] if meta.get('language') else None
        identifiers = {}
        if meta.get('isbn'):
            identifiers['isbn'] = meta.get('isbn').replace('-', '').strip()

        #print(f"[DEBUG] Title: {title}")
        #print(f"[DEBUG] Authors: {authors}")
        #print(f"[DEBUG] Publisher: {publisher}")
        #print(f"[DEBUG] Source: {source}")
        #print(f"[DEBUG] Tags: {tags}")
        #print(f"[DEBUG] Language: {language}")
        #print(f"[DEBUG] Identifiers: {identifiers}")

        # Apply metadata
        if authors:
            #print(f"[DEBUG] Setting authors: {authors}")
            db.set_authors(book_id, authors, notify=True)
        if title:
            #print(f"[DEBUG] Setting title: {title}")
            db.set_title(book_id, title, notify=True)
            lang_code = language[0] if language else None
            sort_title = title_sort(title, None, lang=lang_code)
            #print(f"[DEBUG] Computed sort_title: {sort_title}")
            db.set_title_sort(book_id, sort_title, notify=True)
        if publisher:
            #print(f"[DEBUG] Setting publisher: {publisher}")
            db.set_publisher(book_id, publisher, notify=True)
        if source:
            #print(f"[DEBUG] Setting source tag: {source}")
            db.set_tags(book_id, [source], notify=True)
        if tags:
            #print(f"[DEBUG] Setting tags: {tags}")
            db.set_tags(book_id, tags, notify=True)
        if language:
            #print(f"[DEBUG] Setting language: {language}")
            db.set_languages(book_id, language, notify=True)
        if identifiers:
            #print(f"[DEBUG] Setting identifiers: {identifiers}")
            db.set_identifiers(book_id, identifiers, notify=True)

        #print("[DEBUG] postimport finished")
