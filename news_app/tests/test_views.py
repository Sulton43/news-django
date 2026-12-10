"""O'quvchi sahifalari va API."""
from django.urls import reverse

from news_app.models import Article, Comment


def test_home_is_public(client, db):
    assert client.get(reverse('home')).status_code == 200


def test_home_shows_only_published(client, journalist, make_article):
    make_article(journalist, status=Article.Status.PUBLISHED, title='Nashr etilgan maqola sarlavhasi')
    make_article(journalist, title='Bu hali qoralama maqola sarlavhasi')
    content = client.get(reverse('home')).content.decode()
    assert 'Nashr etilgan maqola sarlavhasi' in content
    assert 'Bu hali qoralama' not in content


def test_draft_is_hidden_from_public(client, journalist, make_article):
    article = make_article(journalist)
    assert client.get(article.get_absolute_url()).status_code == 404
    client.force_login(journalist)
    assert client.get(article.get_absolute_url()).status_code == 200


def test_search(client, journalist, make_article):
    make_article(journalist, status=Article.Status.PUBLISHED, title='Samarqandda festival bo\'lib o\'tdi')
    response = client.get(reverse('home'), {'q': 'Samarqand'})
    assert response.context['page_obj'].paginator.count == 1


def test_reader_can_comment(client, reader, journalist, make_article):
    article = make_article(journalist, status=Article.Status.PUBLISHED)
    client.force_login(reader)
    client.post(reverse('comment_add', args=[article.pk]), {'text': 'Rahmat!'})
    assert Comment.objects.filter(article=article, author=reader).exists()


def test_register_creates_reader(client, db):
    client.post(reverse('register'), {
        'username': 'yangi', 'password1': 'Murakkab-parol-123', 'password2': 'Murakkab-parol-123',
    })
    from django.contrib.auth.models import User
    user = User.objects.get(username='yangi')
    assert not user.groups.exists()          # jurnalist emas, oddiy o'quvchi
    assert hasattr(user, 'profile')          # profil avtomatik yaratildi


def test_api_lists_only_published(client, journalist, make_article):
    make_article(journalist, status=Article.Status.PUBLISHED)
    make_article(journalist)
    data = client.get('/api/news/').json()
    assert data['count'] == 1


def test_api_is_read_only(client, journalist):
    client.force_login(journalist)
    assert client.post('/api/news/', {'title': 'x'}).status_code == 405


def test_login_page_shows_site_name(client, db):
    # LoginView o'zining `site_name` o'zgaruvchisini beradi (server manzili),
    # shuning uchun shablonlarda `brand_name` ishlatiladi.
    html = client.get(reverse('login')).content.decode()
    assert 'Xabarnoma<span>.</span>' in html


def test_login_works(client, reader):
    response = client.post(reverse('login'), {'username': 'reader', 'password': 'pass12345'})
    assert response.status_code == 302
