"""Nashr qolipi qoidalari (rules.py)."""
from news_app.rules import publication_problems

from .conftest import image_file


def test_good_article_has_no_problems(make_article, journalist):
    assert publication_problems(make_article(journalist)) == []


def test_short_title(make_article, journalist):
    problems = publication_problems(make_article(journalist, title='Qisqa'))
    assert any('Sarlavha' in p for p in problems)


def test_all_caps_title(make_article, journalist):
    problems = publication_problems(make_article(journalist, title='SHOSHILINCH XABAR HAMMA OQISIN'))
    assert any('katta harf' in p for p in problems)


def test_exclamation_marks(make_article, journalist):
    problems = publication_problems(make_article(journalist, title='Bunday narsani hech kim kutmagan edi!!!'))
    assert any('!!!' in p for p in problems)


def test_short_content_and_lead(make_article, journalist):
    problems = publication_problems(make_article(journalist, content='juda qisqa matn', lead='qisqa'))
    assert any('Matn' in p for p in problems)
    assert any('Lid' in p for p in problems)


def test_missing_category_source_and_image(make_article, journalist):
    problems = publication_problems(make_article(journalist, category=None, source='', image=''))
    assert any('Kategoriya' in p for p in problems)
    assert any('Manba' in p for p in problems)
    assert any('rasmi' in p for p in problems)


def test_small_image(make_article, journalist):
    problems = publication_problems(make_article(journalist, image=image_file(300, 200)))
    assert any('piksel' in p for p in problems)


def test_tags_required(make_article, journalist):
    article = make_article(journalist)
    article.tags.clear()
    assert any('teg' in p for p in publication_problems(article))
