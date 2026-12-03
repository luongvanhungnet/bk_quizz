from app.services.pdf_text_spacing import spaced_line, repair_page_text


def span(text, gaps=None, font="Arial", y=20):
    chars = []; x = 0
    for i, char in enumerate(text):
        x += (gaps or {}).get(i, 0)
        chars.append(dict(c=char, bbox=(x, 0, x + 5, 10), origin=(x, y)))
        x += 5
    return dict(size=20, font=font, chars=chars)


def test_recovers_vietnamese_spaces_from_geometry_without_changing_letters():
    assert spaced_line([span('đồthịvô', {2: 5, 5: 5})]) == 'đồ thị vô'


def test_keeps_existing_spaces_and_normal_kerning():
    assert spaced_line([span('Machine learning', {2: .3})]) == 'Machine learning'


def test_does_not_split_math_or_rotated_text():
    assert spaced_line([span('xy', {1: 5}, font='CambriaMath')]) == 'xy'
    assert spaced_line([span('xy', {1: 5})], direction=(0, 1)) == 'xy'


def test_does_not_insert_at_superscript_or_accent():
    a = span('x'); b = span('y', {0: 10}, y=14)
    assert spaced_line([a, b]) == 'xy'
    assert spaced_line([span('a\u0301', {1: 5})]) == 'a\u0301'


def test_extractor_repairs_context_but_retains_raw_evidence():
    from app.services.pdf_math_extractor import PdfMathExtractor

    class Page:
        def get_text(self, *args, **kwargs):
            return {'blocks': [{'type': 0, 'lines': [{'bbox': (0, 0, 100, 20),
                    'spans': [span('đồthịvô', {2: 5, 5: 5})]}]}]}

    result = PdfMathExtractor().extract(Page(), 1)
    assert result.raw_text == 'đồthịvô'
    assert result.enhanced_text == 'đồ thị vô'


def test_page_repair_preserves_formula_order_and_ambiguous_text():
    class Page:
        def get_text(self, *args, **kwargs):
            return {'blocks': [{'type': 0, 'lines': [
                {'spans': [span('đồthị', {2: 5})]},
                {'spans': [span('xy', {1: 5})]},
            ]}]}

    original = 'formula = P(D|x)\nđồthị\nxy\nxy'
    repaired = repair_page_text(Page(), original)
    assert repaired == 'formula = P(D|x)\nđồ thị\nxy\nxy'
    assert ''.join(original.split()) == ''.join(repaired.split())
