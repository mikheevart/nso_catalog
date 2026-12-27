from django.core.paginator import Paginator
from django.db.models import Count, Q
from django.shortcuts import get_object_or_404, render
from .models import Category, Organization, Settlement

def catalog_index(request, city_slug=None, cat_slug=None):
    """Главная страница и ЧПУ-разделы каталога (/cherepanovo/, /cherepanovo/shop/, /rubrika/shop/)"""
    organizations = (
        Organization.objects.filter(is_published=True)
        .select_related("settlement")
        .prefetch_related("categories")
    )

    q = request.GET.get("q", "").strip()
    city_slug = city_slug or request.GET.get("city", "").strip()
    cat_slug = cat_slug or request.GET.get("category", "").strip()

    active_city = None
    active_category = None

    if q:
        organizations = organizations.filter(
            Q(name__icontains=q) | Q(address__icontains=q) | Q(description__icontains=q)
        )

    if city_slug:
        active_city = get_object_or_404(Settlement, slug=city_slug)
        organizations = organizations.filter(settlement=active_city)

    if cat_slug:
        active_category = get_object_or_404(Category, slug=cat_slug)
        organizations = organizations.filter(categories=active_category)

    # Города с подсчетом опубликованных организаций
    settlements = Settlement.objects.annotate(
        org_count=Count("organizations", filter=Q(organizations__is_published=True))
    ).filter(org_count__gt=0)

    # Рубрики с подсчетом организаций (учитываем выбранный город, если он задан)
    cat_filter = Q(organizations__is_published=True)
    if active_city:
        cat_filter &= Q(organizations__settlement=active_city)

    categories = Category.objects.annotate(
        org_count=Count("organizations", filter=cat_filter)
    ).filter(org_count__gt=0)

    paginator = Paginator(organizations, 18)
    page_obj = paginator.get_page(request.GET.get("page"))

    context = {
        "page_obj": page_obj,
        "settlements": settlements,
        "categories": categories,
        "q": q,
        "active_city": active_city,
        "active_category": active_category,
        "total_count": paginator.count,
    }
    return render(request, "directory/index.html", context)

def organization_detail(request, slug):
    """Карточка организации с контактами и картой"""
    org = get_object_or_404(
        Organization.objects.select_related("settlement").prefetch_related("categories"),
        slug=slug,
        is_published=True,
    )
    return render(request, "directory/detail.html", {"org": org})
