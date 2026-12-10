"""Rollar va maqola holatlari: qoralama → tekshiruvda → nashr."""
from django.urls import reverse

from news_app.models import Article


def test_reader_cannot_open_editor_pages(client, reader):
    client.force_login(reader)
    assert client.get(reverse('article_create')).status_code == 403
    assert client.get(reverse('review_queue')).status_code == 403


def test_anonymous_is_redirected_to_login(client, db):
    response = client.get(reverse('dashboard'))
    assert response.status_code == 302
    assert reverse('login') in response.url


def test_create_sets_author_automatically(client, journalist, category):
    client.force_login(journalist)
    client.post(reverse('article_create'), {'title': 'Qoralama maqola sarlavhasi', 'action': 'save'})
    article = Article.objects.get()
    assert article.author == journalist
    assert article.status == Article.Status.DRAFT


def test_new_journalist_goes_to_review(client, journalist, make_article):
    article = make_article(journalist)
    client.force_login(journalist)
    client.post(reverse('article_submit', args=[article.pk]))
    article.refresh_from_db()
    assert article.status == Article.Status.REVIEW


def test_trusted_journalist_publishes_directly(client, trusted_journalist, make_article):
    article = make_article(trusted_journalist)
    client.force_login(trusted_journalist)
    client.post(reverse('article_submit', args=[article.pk]))
    article.refresh_from_db()
    assert article.status == Article.Status.PUBLISHED
    assert article.published_at is not None


def test_submit_blocked_when_template_not_met(client, trusted_journalist, make_article):
    article = make_article(trusted_journalist, content='qisqa')
    client.force_login(trusted_journalist)
    client.post(reverse('article_submit', args=[article.pk]))
    article.refresh_from_db()
    assert article.status == Article.Status.DRAFT


def test_journalist_cannot_edit_others_article(client, journalist, trusted_journalist, make_article):
    article = make_article(trusted_journalist)
    client.force_login(journalist)
    assert client.get(reverse('article_edit', args=[article.pk])).status_code == 403


def test_editor_approves(client, editor, journalist, make_article):
    article = make_article(journalist, status=Article.Status.REVIEW)
    client.force_login(editor)
    client.post(reverse('article_approve', args=[article.pk]))
    article.refresh_from_db()
    assert article.status == Article.Status.PUBLISHED


def test_editor_rejects_with_note(client, editor, journalist, make_article):
    article = make_article(journalist, status=Article.Status.REVIEW)
    client.force_login(editor)
    client.post(reverse('article_reject', args=[article.pk]), {'note': 'Manbani aniqlashtiring'})
    article.refresh_from_db()
    assert article.status == Article.Status.REJECTED
    assert article.editor_note == 'Manbani aniqlashtiring'


def test_journalist_cannot_approve(client, journalist, make_article):
    article = make_article(journalist, status=Article.Status.REVIEW)
    client.force_login(journalist)
    assert client.post(reverse('article_approve', args=[article.pk])).status_code == 403


def test_untrusted_edit_of_published_goes_back_to_review(client, journalist, make_article):
    article = make_article(journalist, status=Article.Status.PUBLISHED)
    client.force_login(journalist)
    client.post(reverse('article_edit', args=[article.pk]), {
        'title': article.title, 'lead': article.lead, 'content': article.content,
        'category': article.category_id, 'tags': list(article.tags.values_list('pk', flat=True)),
        'source': article.source, 'action': 'save',
    })
    article.refresh_from_db()
    assert article.status == Article.Status.REVIEW
