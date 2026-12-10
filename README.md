# Xabarnoma — newsroom publishing platform (Django)

A news website where **only the newsroom's journalists publish** and everyone else reads.
Think of a Japanese *note*-style author page, but for a real editorial team like *Kun.uz*:
articles must pass an automatic **publication template** before they go live, and new
journalists' articles are **reviewed by an editor**.

![Home page](docs/screenshots/home.png)

## Features

| Role | What they can do |
|---|---|
| **Reader** (anyone) | Read articles, browse by category / tag, search. Registered readers can comment. |
| **Journalist** (added by the newsroom) | Write articles, save drafts, submit for publication, public author page. |
| **Trusted journalist** | Articles that pass the template are published immediately. |
| **Editor** | Review queue, approve / reject with a note, unpublish, moderate comments. |

**Article workflow:** `Draft → In review → Published` (or `Rejected` with the editor's note).

**Publication template** (`news_app/rules.py`) — an article can be submitted only if:
- title is 10–120 characters, not ALL CAPS, no `!!!`
- lead is 100–300 characters, body has at least 150 words
- category, at least one tag and a source are set
- cover image is at least 600×300 px

The template checks the *form* of an article; the editor checks the *content* of new journalists' work.

| Journalist editor with live template checklist | Editor review |
|---|---|
| ![Editor](docs/screenshots/edit.png) | ![Review](docs/screenshots/reviewdetail.png) |

**REST API** (read-only): `GET /api/news/`, `GET /api/news/<id>/` — published articles only, paginated.

## Tech stack

Python · Django 6.1 · Django REST Framework · SQLite · Bootstrap 5 · pytest

Key Django concepts used: custom model manager, `TextChoices` status field, ModelForms,
groups-based role permissions, custom view decorators, signals (auto-created profiles),
data migrations, `select_related` / `prefetch_related`, management command, context processor.

## Run locally

```bash
git clone https://github.com/Sulton43/news-django.git
cd news-django
python -m venv venv
source venv/bin/activate          # Windows: venv\Scripts\activate
pip install -r requirements.txt
python manage.py migrate
python manage.py seed_demo        # demo users, categories and articles
python manage.py runserver
```

Demo accounts (password `demo12345`): `muharrir` (editor), `dilnoza` (trusted journalist),
`aziz` (new journalist), `oquvchi` (reader). Admin panel: `/admin/` (log in as `muharrir`).

To make someone a journalist: admin panel → Users → add them to the **Journalists** group.
To trust a journalist: admin panel → Profiles → tick **Ishonchli jurnalist**.

## Tests

```bash
pytest
```

27 tests cover the publication template, role permissions, the review workflow, public pages and the API.

## Project structure

```
news/                 project settings and root URLs
news_app/
    models.py         Article, Category, Tag, Profile, Comment
    rules.py          publication template (what an article needs to be published)
    permissions.py    roles: reader / journalist / editor
    views.py          pages for readers, journalists and editors + API
    templates/        base.html and page templates (Bootstrap 5)
    tests/            pytest tests
docs/OZGARISHLAR.md   detailed explanation of the code (in Uzbek)
```

---

### 日本語の概要

ニュース編集部向けの記事投稿プラットフォームです。記事を書けるのは編集部の記者のみで、
一般ユーザーは閲覧・コメントができます。記事は自動の「公開テンプレート」（タイトル長、リード文、
本文の語数、カテゴリ、出典、カバー画像など）をクリアしないと提出できず、新人記者の記事は
編集者の承認後に公開されます。Django、Django REST Framework、pytest を使用しています。

---

*Built by Sulton as a university Django course project (JDU).*
