"""Match normalized quotes while retaining the original source substring."""
import re
import unicodedata


def original_span(document, page, quote):
    if not quote.strip():
        raise ValueError('Empty quote')
    for raw in [document[page - 1].get_text(sort=True), document[page - 1].get_text()]:
        chars, mapping = [], []
        for index, char in enumerate(raw):
            for decomposed in unicodedata.normalize('NFD', char):
                chars.append(decomposed)
                mapping.append(index)
        pattern = r'\s+'.join(re.escape(t) for t in unicodedata.normalize('NFD', quote).split())
        match = re.search(pattern, ''.join(chars))
        if match:
            return raw[mapping[match.start()]:mapping[match.end() - 1] + 1]
    raise ValueError('Source quote not found on original page: ' + str(page))
