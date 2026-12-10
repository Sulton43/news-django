from django.contrib import admin

from .models import Article, Category, Comment, Profile, Tag


@admin.register(Article)
class ArticleAdmin(admin.ModelAdmin):
    list_display = ('title', 'author', 'category', 'status', 'published_at')
    list_filter = ('status', 'category')
    search_fields = ('title', 'lead', 'content')
    list_select_related = ('author', 'category')
    filter_horizontal = ('tags',)
    readonly_fields = ('created_at', 'updated_at')


@admin.register(Profile)
class ProfileAdmin(admin.ModelAdmin):
    list_display = ('user', 'position', 'is_trusted')
    list_editable = ('is_trusted',)
    search_fields = ('user__username', 'position')


@admin.register(Comment)
class CommentAdmin(admin.ModelAdmin):
    list_display = ('author', 'article', 'created_at')
    search_fields = ('text',)


admin.site.register(Category)
admin.site.register(Tag)
