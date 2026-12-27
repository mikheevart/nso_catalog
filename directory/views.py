import uuid
from django.contrib import messages
from django.core.paginator import Paginator
from django.db.models import BooleanField, Case, Count, Q, Value, When
from django.shortcuts import get_object_or_404, redirect, render
from django.utils import timezone
from parser.services.osm_parser import translit_slug
from .forms import PublicOrganizationForm
from .models import Category, Organization, Settlement

def catalog_index(request, city_slug=None, cat_slug=None):
    today = timezone.localdate()
    organizations = (
        Organization.objects.filter(is_published=True)
        .annotate(
            active_vip=Case(
                When(Q(is_vip=True) & (Q(vip_until__isnull=True) | Q(vip_until__gte=today)), then=Value(True)),
                default=Value(False),
                output_field=BooleanField(),
            )
        )
        .select_related("settlement")
        .prefetch_related("categories")
        .order_by("-active_vip", "-updated_at")
    )

    q = request.GET.get("q", "").strip()
    city_slug = city_slug or request.GET.get("city", "").strip()
    cat_slug = cat_slug or request.GET.get("category", "").strip()

    active_city = None
    active_category = None

    if q:
        q_norm = q.lower().replace("ё", "е")
        matched_ids = [
            org.id
            for org in organizations.only("id", "name", "address", "description")
            if q_norm in org.name.lower().replace("ё", "е")
            or q_norm in org.address.lower().replace("ё", "е")
            or q_norm in org.description.lower().replace("ё", "е")
        ]
        organizations = organizations.filter(id__in=matched_ids)

    if city_slug:
        active_city = get_object_or_404(Settlement, slug=city_slug)
        organizations = organizations.filter(settlement=active_city)

    if cat_slug:
        active_category = get_object_or_404(Category, slug=cat_slug)
        organizations = organizations.filter(categories=active_category)

    settlements = Settlement.objects.annotate(
        org_count=Count("organizations", filter=Q(organizations__is_published=True))
    ).filter(org_count__gt=0)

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
    org = get_object_or_404(
        Organization.objects.select_related("settlement").prefetch_related("categories"),
        slug=slug,
        is_published=True,
    )
    return render(request, "directory/detail.html", {"org": org})

def add_organization(request):
    if request.method == "POST":
        form = PublicOrganizationForm(request.POST)
        if form.is_valid():
            org = form.save(commit=False)
            org.slug = translit_slug(org.name, uuid.uuid4().hex[:6])
            org.source = "user_form"
            org.is_published = False
            org.save()
            form.save_m2m()
            messages.success(request, "Спасибо! Заявка на добавление организации отправлена на модерацию.")
            return redirect("directory:index")
    else:
        form = PublicOrganizationForm()

    return render(request, "directory/add_org.html", {"form": form})
