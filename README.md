# PBook Importer per Calibre

Il plugin registra **PBOOK** come formato per le schede dei libri fisici. Calibre conserva il file `.pbook` nella biblioteca, legge i metadati incorporati e mostra il contenuto del file nel visualizzatore integrato.

## Installazione

1. In Calibre apri **Preferenze → Plugin → Carica plugin da file** e seleziona [PBook Importer.zip](PBook%20Importer.zip). Il nome interno è lo stesso della versione 1.1.0, quindi Calibre la aggiorna.
2. Riavvia Calibre.
3. Al primo caricamento della versione 1.2.1 o successiva, il plugin abilita **PBOOK** nel visualizzatore interno. Puoi cambiare la scelta in **Preferenze → Comportamento**. Se hai associato il doppio clic a un'altra azione, ripristina **Visualizza**.
4. Se uno stesso libro ha più formati e vuoi che il doppio clic apra PBOOK, porta **PBOOK** sopra gli altri formati nell'ordine di preferenza. Puoi anche aprire il singolo formato dal pannello dei dettagli del libro.

Per creare lo ZIP a partire dal sorgente, inserisci `__init__.py` e `plugin-import-name-pbook_import.txt` alla radice dell'archivio.

## Utilizzo

- Aggiungi il file tramite **Aggiungi libri**. Titolo, autori, editore, data di pubblicazione, lingua, ISBN valido e tag vengono letti dal file. Alle schede viene assegnato il tag `Physical`. La fonte, se presente, è disponibile come tag.
- Cerca i libri fisici con `formats:PBOOK` o `tags:=Physical`. Restano disponibili le normali ricerche per titolo, autore, editore e ISBN.
- Per correggere una scheda già importata con la versione precedente, apri **Modifica metadati**, seleziona **PBOOK** nell'elenco dei formati e usa il pulsante per impostare i metadati dal formato selezionato. Puoi mantenere la scheda e gli altri formati già presenti.
- **Scarica metadati** usa titolo, autori e identificatori della scheda di Calibre. Le modifiche al catalogo e i metadati scaricati non riscrivono automaticamente il file PBOOK. Il visualizzatore mostra il contenuto del file originale.

## Esempio

```ini
[metadata]
title=I vostri nomi sono scritti nei cieli
author=Davide Perillo
publisher=Rizzoli
isbn=9788817163835
source=Archivio
publication_date=2025-01-02
language=it
tag=Physical
```

Il lettore accetta file UTF-8 e Latin-1. L'importazione, la ricerca e la visualizzazione sono state verificate su Calibre 9.16 per Windows.

## Riferimenti

- [API dei plugin Calibre](https://manual.calibre-ebook.com/plugins.html)
- [Visualizzazione e preferenze dei formati nel manuale](https://manual.calibre-ebook.com/gui.html#view)
- [Scelta del formato e del visualizzatore nel fork Calibre](https://github.com/msavazzi/calibre/blob/master/src/calibre/gui2/actions/view.py)

GPL v3 · © 2025 Massimo Savazzi
