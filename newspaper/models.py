# newspaper/models.py
from django.db import models
from django.contrib.auth.models import User


class Reader(models.Model):
    user = models.OneToOneField(
        User,
        on_delete=models.CASCADE,
        null=True,
        blank=True,
        related_name='reader_profile'
    )
    full_name = models.CharField(max_length=150)
    email = models.EmailField(unique=True, null=True, blank=True)
    password_hash = models.CharField(max_length=255, null=True, blank=True)
    created_at = models.DateTimeField(auto_now_add=True)
    is_premium = models.BooleanField(default=False)

    class Meta:
        db_table = "newspaper_reader"

    def __str__(self):
        return self.full_name


class Author(models.Model):
    user = models.OneToOneField(
        User,
        on_delete=models.CASCADE,
        null=True,
        blank=True,
        related_name="author_profile",
    )
    full_name = models.CharField(max_length=150)
    bio = models.TextField(blank=True, null=True)
    email = models.EmailField(blank=True, null=True)
    created_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        db_table = "newspaper_author"

    def __str__(self):
        return self.full_name


class Category(models.Model):
    name = models.CharField(max_length=100, unique=True)
    description = models.TextField(blank=True, null=True)

    class Meta:
        db_table = "newspaper_category"

    def __str__(self):
        return self.name


class Tag(models.Model):
    """
    Haber etiketleri (örn: Sağlık, Ekonomi, Teknoloji)
    """
    name = models.CharField(max_length=50, unique=True)

    class Meta:
        db_table = "newspaper_tag"
        verbose_name = "Tag"
        verbose_name_plural = "Tags"

    def __str__(self):
        return self.name


class Article(models.Model):
    STATUS_CHOICES = (
        ("draft", "Draft"),
        ("published", "Published"),
    )

    author = models.ForeignKey(
        Author,
        on_delete=models.CASCADE,
        related_name="articles",
        db_column="author_id",
    )
    category = models.ForeignKey(
        Category,
        on_delete=models.SET_NULL,
        null=True,
        related_name="articles",
        db_column="category_id",
    )
    title = models.CharField(max_length=200)
    content = models.TextField()
    published_at = models.DateTimeField(blank=True, null=True)
    status = models.CharField(max_length=10, choices=STATUS_CHOICES, default="draft")
    view_count = models.IntegerField(default=0)

    image_url = models.URLField(blank=True, null=True)
    summary = models.CharField(max_length=300, blank=True, null=True)

    # DB’deki join tablosu: newspaper_article_tags
    tags = models.ManyToManyField(
        Tag,
        related_name="articles",
        blank=True,
        db_table="newspaper_article_tags",
    )

    class Meta:
        db_table = "newspaper_article"

    def __str__(self):
        return self.title


class Media(models.Model):
    MEDIA_TYPES = (
        ("image", "Image"),
        ("video", "Video"),
        ("embed", "Embed"),
    )

    article = models.ForeignKey(
        Article,
        on_delete=models.CASCADE,
        related_name="media_items",
        db_column="article_id",
    )
    media_type = models.CharField(max_length=20, choices=MEDIA_TYPES, default="image")
    url = models.URLField()
    caption = models.TextField(blank=True, null=True)

    # DB kolon adı: position
    position = models.IntegerField(default=0)

    # DB kolon adı: uploaded_at
    uploaded_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        db_table = "newspaper_media"
        ordering = ["position", "id"]

    def __str__(self):
        return f"{self.article.title} – {self.media_type}"


class Comment(models.Model):
    article = models.ForeignKey(
        Article,
        on_delete=models.CASCADE,
        related_name="comments",
        db_column="article_id",
    )
    reader = models.ForeignKey(
        Reader,
        on_delete=models.CASCADE,
        related_name="comments",
        db_column="reader_id",
    )
    content = models.TextField()
    created_at = models.DateTimeField(auto_now_add=True)
    is_approved = models.BooleanField(default=True)

    class Meta:
        db_table = "newspaper_comment"

    def __str__(self):
        return f"Comment by {self.reader} on {self.article}"


class Role(models.Model):
    """
    PostgreSQL'de SQL ile oluşturduğumuz newspaper_role tablosu.
    """
    name = models.CharField(max_length=50, unique=True)
    description = models.TextField(blank=True, null=True)

    class Meta:
        db_table = "newspaper_role"
        managed = False

    def __str__(self):
        return self.name


class UserRole(models.Model):
    """
    PostgreSQL'de SQL ile oluşturduğumuz newspaper_user_role tablosu.
    """
    user = models.ForeignKey(
        User,
        on_delete=models.CASCADE,
        related_name="newspaper_roles",
        db_column="user_id",
    )
    role = models.ForeignKey(
        Role,
        on_delete=models.CASCADE,
        related_name="user_roles",
        db_column="role_id",
    )
    assigned_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        db_table = "newspaper_user_role"
        managed = False
        unique_together = ("user", "role")

    def __str__(self):
        return f"{self.user.username} → {self.role.name}"


class ReadingList(models.Model):
    reader = models.ForeignKey(
        Reader,
        on_delete=models.CASCADE,
        related_name="reading_list",
        db_column="reader_id",
    )
    article = models.ForeignKey(
        Article,
        on_delete=models.CASCADE,
        related_name="saved_by",
        db_column="article_id",
    )
    saved_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        db_table = "newspaper_reading_list"
        managed = False
        constraints = [
            models.UniqueConstraint(
                fields=["reader", "article"],
                name="uq_readinglist_reader_article",
            )
        ]

    def __str__(self):
        return f"{self.reader.full_name} saved {self.article.title}"


class Reaction(models.Model):
    REACTION_CHOICES = (
        ("like", "Like"),
        ("love", "Love"),
    )

    reader = models.ForeignKey(
        Reader,
        on_delete=models.CASCADE,
        related_name="reactions",
        db_column="reader_id",
    )
    article = models.ForeignKey(
        Article,
        on_delete=models.CASCADE,
        related_name="reactions",
        db_column="article_id",
    )
    reaction_type = models.CharField(
        max_length=20,
        choices=REACTION_CHOICES,
        db_column="reaction_type",
    )
    created_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        db_table = "newspaper_reaction"
        managed = False
        constraints = [
            models.UniqueConstraint(
                fields=["reader", "article"],
                name="uq_reaction_reader_article",
            )
        ]

    def __str__(self):
        return f"{self.reader.full_name} → {self.reaction_type} ({self.article.title})"