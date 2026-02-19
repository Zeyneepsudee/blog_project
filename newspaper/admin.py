from django.contrib import admin
from .models import (
    Reader,
    Author,
    Category,
    Tag,
    Article,
    Media,
    Comment,
    Role,
    UserRole,
    ReadingList,
    Reaction,
)

# --- Inlines ---
class MediaInline(admin.TabularInline):
    model = Media
    extra = 1
    fields = ("media_type", "url", "caption", "position")
    ordering = ("position",)


# --- Admin kayıtları ---
@admin.register(Reader)
class ReaderAdmin(admin.ModelAdmin):
    list_display = ("full_name", "email", "is_premium", "created_at")
    search_fields = ("full_name", "email")


@admin.register(Author)
class AuthorAdmin(admin.ModelAdmin):
    list_display = ("full_name", "email", "created_at")
    search_fields = ("full_name", "email")


@admin.register(Category)
class CategoryAdmin(admin.ModelAdmin):
    list_display = ("name",)
    search_fields = ("name",)


@admin.register(Tag)
class TagAdmin(admin.ModelAdmin):
    list_display = ("name",)
    search_fields = ("name",)


@admin.register(Article)
class ArticleAdmin(admin.ModelAdmin):
    list_display = ("title", "author", "category", "status", "published_at", "view_count")
    list_filter = ("status", "category", "author", "tags")
    search_fields = ("title", "content", "author__full_name")
    filter_horizontal = ("tags",)
    inlines = [MediaInline]


@admin.register(Media)
class MediaAdmin(admin.ModelAdmin):
    list_display = ("article", "media_type", "position", "uploaded_at")
    list_filter = ("media_type",)
    search_fields = ("article__title", "url", "caption")
    ordering = ("-uploaded_at",)


@admin.register(Comment)
class CommentAdmin(admin.ModelAdmin):
    list_display = ("article", "reader", "is_approved", "created_at")
    list_filter = ("is_approved",)
    search_fields = ("content", "reader__full_name", "article__title")


@admin.register(Role)
class RoleAdmin(admin.ModelAdmin):
    list_display = ("name",)
    search_fields = ("name",)


@admin.register(UserRole)
class UserRoleAdmin(admin.ModelAdmin):
    list_display = ("user", "role", "assigned_at")
    list_filter = ("role",)
    search_fields = ("user__username", "role__name")


@admin.register(ReadingList)
class ReadingListAdmin(admin.ModelAdmin):
    list_display = ("reader", "article", "saved_at")
    list_filter = ("saved_at",)
    search_fields = ("reader__full_name", "article__title")
    ordering = ("-saved_at",)


@admin.register(Reaction)
class ReactionAdmin(admin.ModelAdmin):
    list_display = ("reader", "article", "reaction_type", "created_at")
    list_filter = ("reaction_type", "created_at")
    search_fields = ("reader__full_name", "article__title")
    ordering = ("-created_at",)