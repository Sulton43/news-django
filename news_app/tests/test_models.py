import pytest
from news_app.models import Article

@pytest.mark.django_db
def test_article_title():
    maqola = Article.objects.create(title="test", content="test content")
    assert str(maqola) == "test"
    assert maqola.title == "test"
