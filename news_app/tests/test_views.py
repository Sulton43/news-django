import pytest
from django.contrib.auth.models import User


@pytest.mark.django_db
def test_article_list_status(client):
    foydalanuvchi = User.objects.create_user(username='testuser', password='testpassword')
    client.force_login(foydalanuvchi)
    response = client.get('/articles/')
    assert response.status_code == 200