import uuid
from django.contrib import messages
from django.core.paginator import Paginator
from django.db.models import BooleanField, Case, Count, Q, Value, When
from django.shortcuts import get_object_or_404, redirect, render
from django.utils import timezone
from directory.models import Settlement
from parser.services.osm_parser import translit_slug
from .forms import PublicVacancyForm
from .models import Vacancy

def vacancy_list(request, city_slug=None):
    today = timezone.localdate()
    vacancies = (
        Vacancy.objects.filter(is_published=True)
        .annotate(
            active_vip=Case(
                When(Q(is_vip=True) & (Q(vip_until__isnull=True) | Q(vip_until__gte=today)), then=Value(True)),
                default=Value(False),
                output_field=BooleanField(),
            )
        )
        .select_related("settlement", "organization")
        .order_by("-active_vip", "-created_at")
    )

    q = request.GET.get("q", "").strip()
    emp_type = request.GET.get("type", "").strip()
    city_slug = city_slug or request.GET.get("city", "").strip()

    active_city = None
    if city_slug:
        active_city = get_object_or_404(Settlement, slug=city_slug)
        vacancies = vacancies.filter(settlement=active_city)

    if emp_type:
        vacancies = vacancies.filter(employment_type=emp_type)

    if q:
        q_norm = q.lower().replace("ё", "е")
        matched_ids = [
            v.id
            for v in vacancies.only("id", "title", "employer_name", "description")
            if q_norm in v.title.lower().replace("ё", "е")
            or q_norm in v.employer_name.lower().replace("ё", "е")
            or q_norm in v.description.lower().replace("ё", "е")
        ]
        vacancies = vacancies.filter(id__in=matched_ids)

    settlements = Settlement.objects.annotate(
        vac_count=Count("vacancies", filter=Q(vacancies__is_published=True))
    ).filter(vac_count__gt=0)

    paginator = Paginator(vacancies, 15)
    page_obj = paginator.get_page(request.GET.get("page"))

    context = {
        "page_obj": page_obj,
        "settlements": settlements,
        "active_city": active_city,
        "emp_choices": Vacancy.EMPLOYMENT_CHOICES,
        "active_type": emp_type,
        "q": q,
        "total_count": paginator.count,
    }
    return render(request, "jobs/list.html", context)

def vacancy_detail(request, slug):
    vacancy = get_object_or_404(
        Vacancy.objects.select_related("settlement", "organization"),
        slug=slug,
        is_published=True,
    )
    return render(request, "jobs/detail.html", {"vacancy": vacancy})

def add_vacancy(request):
    if request.method == "POST":
        form = PublicVacancyForm(request.POST)
        if form.is_valid():
            vac = form.save(commit=False)
            vac.slug = translit_slug(vac.title, uuid.uuid4().hex[:6])
            vac.source = "user_form"
            vac.is_published = False
            vac.save()
            messages.success(request, "Спасибо! Вакансия отправлена и появится на сайте после проверки модератором.")
            return redirect("jobs:list")
    else:
        form = PublicVacancyForm()

    return render(request, "jobs/add_vacancy.html", {"form": form})
