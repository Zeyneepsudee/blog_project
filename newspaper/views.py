from django.contrib.auth import logout
from django.contrib import messages
from django.contrib.auth.decorators import login_required
from django.db.models import Count, Q
from django.shortcuts import render, get_object_or_404, redirect

from .models import (
    Article, Author, Reader, Category,
    ReadingList, Reaction, Media
)
from .forms import CommentForm


def _get_or_create_reader_for_user(user):
    """
    Login olmuş Django User için Reader profilini garanti eder.
    Email unique olduğu için boşsa dummy üretir.
    """
    default_full_name = user.get_full_name() or user.username
    default_email = user.email or f"user_{user.id}@example.local"

    reader, _ = Reader.objects.get_or_create(
        user=user,
        defaults={"full_name": default_full_name, "email": default_email}
    )
    # full_name boş kalmışsa güncelle
    if not reader.full_name:
        reader.full_name = default_full_name
        reader.save(update_fields=["full_name"])
    return reader


def home(request):
    category_id = request.GET.get("category")

    qs = Article.objects.filter(status="published").order_by("-published_at")

    if category_id:
        qs = qs.filter(category_id=category_id)

    featured_articles = qs[:3]
    other_articles = qs
    categories = Category.objects.all().order_by("name")

    context = {
        "featured_articles": featured_articles,
        "articles": other_articles,
        "categories": categories,
        "active_category": category_id,
    }
    return render(request, "newspaper/home.html", context)


def article_detail(request, pk):
    article = get_object_or_404(Article, pk=pk)

    # yorumlar
    comments = article.comments.select_related("reader").order_by("-created_at")
    authors = Author.objects.all().order_by("full_name")

    # medya (db’de ordering position ile)
    media_items = article.media_items.all().order_by("position", "id")

    # like sayısı
    like_count = Reaction.objects.filter(article=article, reaction_type="like").count()

    saved = False
    reacted = False
    reader = None

    if request.user.is_authenticated:
        reader = _get_or_create_reader_for_user(request.user)

        saved = ReadingList.objects.filter(reader=reader, article=article).exists()
        reacted = Reaction.objects.filter(reader=reader, article=article).exists()

        # yorum post
        if request.method == "POST":
            form = CommentForm(request.POST)
            if form.is_valid():
                comment = form.save(commit=False)
                comment.reader = reader
                comment.article = article
                comment.is_approved = True
                comment.save()
                return redirect("newspaper:article_detail", pk=article.pk)
        else:
            form = CommentForm()
    else:
        form = None

    context = {
        "article": article,
        "comments": comments,
        "authors": authors,
        "form": form,
        "saved": saved,
        "reacted": reacted,
        "like_count": like_count,
        "media_items": media_items,
    }
    return render(request, "newspaper/article_detail.html", context)


@login_required
def toggle_save(request, pk):
    if request.method != "POST":
        return redirect("newspaper:article_detail", pk=pk)

    article = get_object_or_404(Article, pk=pk)
    reader = _get_or_create_reader_for_user(request.user)

    obj, created = ReadingList.objects.get_or_create(reader=reader, article=article)
    if not created:
        obj.delete()

    return redirect("newspaper:article_detail", pk=pk)


@login_required
def toggle_like(request, pk):
    if request.method != "POST":
        return redirect("newspaper:article_detail", pk=pk)

    article = get_object_or_404(Article, pk=pk)
    reader = _get_or_create_reader_for_user(request.user)

    # 1 kullanıcı 1 habere 1 reaction (UNIQUE) → toggle
    obj = Reaction.objects.filter(reader=reader, article=article).first()
    if obj:
        obj.delete()
    else:
        Reaction.objects.create(reader=reader, article=article, reaction_type="like")

    return redirect("newspaper:article_detail", pk=pk)


def logout_view(request):
    logout(request)
    return redirect("newspaper:home")


@login_required
def subscribe(request):
    reader = _get_or_create_reader_for_user(request.user)

    if request.method == "POST":
        reader.is_premium = True
        reader.save(update_fields=["is_premium"])
        messages.success(request, "Aboneliğin başarıyla aktif edildi.")

    return render(request, "newspaper/subscribe.html", {"reader": reader})


@login_required
def profile(request):
    reader = _get_or_create_reader_for_user(request.user)

    # Kaydedilenler
    saved_items = (
        ReadingList.objects
        .filter(reader=reader)
        .select_related("article", "article__author", "article__category")
        .order_by("-saved_at")
    )

    # Beğenilenler
    liked_items = (
        Reaction.objects
        .filter(reader=reader)
        .select_related("article", "article__author", "article__category")
        .order_by("-created_at")
    )

    # İstersen yorumlar
    comments = (
        reader.comments
        .select_related("article")
        .order_by("-created_at")
    )

    context = {
        "reader": reader,
        "saved_items": saved_items,
        "liked_items": liked_items,
        "comments": comments,
    }
    return render(request, "newspaper/profile.html", context)