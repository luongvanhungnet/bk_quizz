"""Create a new, auditable source snapshot from PDF geometry; never rewrite a run."""
import argparse
import hashlib
import json
from pathlib import Path
import sys

ROOT = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ROOT / 'rag-service'))
import pymupdf
from app.services.pdf_text_spacing import repair_page_text


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument('--sources', type=Path, required=True)
    parser.add_argument('--inventory', type=Path, required=True)
    parser.add_argument('--output-dir', type=Path, required=True)
    args = parser.parse_args()
    args.output_dir.mkdir(parents=True, exist_ok=False)
    inventory = {s['course']: s for s in json.loads(args.inventory.read_text(encoding='utf8'))}
    sources = json.loads(args.sources.read_text(encoding='utf8'))
    corrected = []; changes = []
    for row in sources:
        metadata = row['metadata']; source = inventory[metadata['course']]
        pdf = Path(source['path']); digest = hashlib.sha256(pdf.read_bytes()).hexdigest()
        assert digest == metadata['source_pdf_sha256'], 'PDF provenance mismatch'
        with pymupdf.open(pdf) as doc:
            page = doc[metadata['pdf_page'] - 1]
            text = repair_page_text(page, row['text'])
            raw = page.get_text(sort=True).strip()
        # Geometry repairs whitespace only: no edited words, punctuation or formulas.
        assert ''.join(text.split()) == ''.join(row['text'].split()), 'Non-whitespace difference requires review'
        assert ''.join(raw.split()) == ''.join(row['text'].split()), 'Snapshot is not this PDF page'
        new = dict(row, text=text, raw_text=row['text'], metadata=dict(metadata,
            native_text_sha256=hashlib.sha256(text.encode()).hexdigest(),
            original_native_text_sha256=hashlib.sha256(row['text'].encode()).hexdigest(),
            normalization='pdf-glyph-gap-v1', native_start=0, native_end=len(text)))
        corrected.append(new)
        changes.append(dict(id=row['id'],pdf_page=metadata['pdf_page'],raw_sha256=new['metadata']['original_native_text_sha256'],
                            corrected_sha256=new['metadata']['native_text_sha256'],whitespace_only=True))
    (args.output_dir/'sources.json').write_text(json.dumps(corrected,ensure_ascii=False,indent=2),encoding='utf8')
    (args.output_dir/'audit.json').write_text(json.dumps(dict(input=str(args.sources.resolve()),changes=changes,
        note='New source version for future inference. Previous generation prompts and results are unchanged.'),indent=2),encoding='utf8')
    print('CORRECTED_SOURCES',len(corrected),str(args.output_dir.resolve()))


if __name__ == '__main__':
    main()
