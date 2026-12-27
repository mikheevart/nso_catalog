import csv
import json
import os
import re
import requests
from directory.models import Organization, Settlement
from jobs.models import Vacancy
from parser.services.osm_parser import translit_slug

CSV_DUMP_URL = "https://opendata." + "trudvsem.ru/csv/vacancy_7.csv"

def extract_settlement_from_address(address_str: str) -> str:
    """Извлекает название города, рабочего поселка или села из адреса ТрудВсем."""
    if not address_str:
        return "Новосибирская область"

    # Ищем паттерны: "город Черепаново", "г. Бердск", "р.п. Линево", "село Безменово", "Озерный поселок"
    patterns = [
        r"(?:город|г\.)\s+([А-ЯЁ][а-яё\-]+(?:\s+[А-ЯЁ][а-яё\-]+)?)",
        r"(?:рабочий поселок|р\.п\.|пгт\.?|поселок|пос\.)\s+([А-ЯЁ][а-яё\-]+(?:\s+[А-ЯЁ][а-яё\-]+)?)",
        r"([А-ЯЁ][а-яё\-]+)\s+(?:поселок|село|деревня)",
        r"(?:село|с\.|деревня|д\.)\s+([А-ЯЁ][а-яё\-]+(?:\s+[А-ЯЁ][а-яё\-]+)?)",
    ]
    for pat in patterns:
        match = re.search(pat, address_str)
        if match:
            name = match.group(1).strip()
            if name.lower() not in ("новосибирская", "область", "район"):
                return name

    if "новосибирск," in address_str.lower() or address_str.lower().endswith("новосибирск"):
        return "Новосибирск"

    # Если указан только район (например "Новосибирская область, Черепановский район")
    dist_match = re.search(r"([А-ЯЁ][а-яё\-]+\s+район)", address_str)
    if dist_match:
        return dist_match.group(1).strip()

    return "Новосибирская область"

def map_employment_type(schedule: str, busy: str) -> str:
    s = f"{schedule} {busy}".lower()
    if "вахт" in s:
        return "watch"
    if "смен" in s or "гибк" in s:
        return "shift"
    if "частич" in s or "неполн" in s or "совмест" in s:
        return "part"
    return "full"

def parse_salary(val: str):
    if not val:
        return None
    digits = re.sub(r"[^\d]", "", str(val).split(".")[0])
    num = int(digits) if digits else 0
    return num if num > 0 else None

def extract_phone_from_contact_list(raw_json: str) -> str:
    if not raw_json:
        return ""
    try:
        items = json.loads(raw_json)
        if isinstance(items, list):
            for entry in items:
                val = str(entry.get("contactValue", "")).strip()
                # Берем значение, похожее на телефон (содержит цифры и не содержит @)
                if val and "@" not in val and sum(c.isdigit() for c in val) >= 6:
                    return val
    except Exception:
        pass
    return ""

def fetch_trudvsem_vacancies(
    city_filter: str = "",
    file_path: str = "",
    limit: int = 0,
    pages: int = 0,
    auto_publish: bool = False,
) -> dict:
    city_filter_norm = city_filter.strip().lower().replace("ё", "е")

    if file_path:
        if not os.path.exists(file_path):
            raise FileNotFoundError(f"Файл не найден: {file_path}")
        with open(file_path, "r", encoding="utf-8", errors="replace") as f:
            return _process_csv_lines(f, city_filter_norm, auto_publish)

    headers = {"User-Agent": "Mozilla/5.0 (Windows NT 10.0; Win64; x64) Chrome/131.0.0.0"}
    with requests.get(CSV_DUMP_URL, headers=headers, stream=True, timeout=(10, 60)) as resp:
        resp.raise_for_status()
        lines = (line.decode("utf-8", errors="replace") for line in resp.iter_lines())
        return _process_csv_lines(lines, city_filter_norm, auto_publish)

def _process_csv_lines(lines_iter, city_filter_norm: str, auto_publish: bool) -> dict:
    created_count = 0
    updated_count = 0
    scanned_count = 0

    first_line = next(lines_iter, "")
    if not first_line:
        return {"scanned": 0, "created": 0, "updated": 0}

    delimiter = "|" if first_line.count("|") > first_line.count(",") else ","
    fieldnames = next(csv.reader([first_line], delimiter=delimiter), [])

    dict_reader = csv.DictReader(lines_iter, fieldnames=fieldnames, delimiter=delimiter)

    for row in dict_reader:
        scanned_count += 1

        # Пропускаем удаленные или неодобренные вакансии
        if str(row.get("deleted", "")).strip().lower() == "true":
            continue

        region_code = str(row.get("stateRegionCode") or "").strip()
        region_name = str(row.get("regionName") or "").strip()
        address_str = str(row.get("vacancyAddress") or "").strip()

        # Только Новосибирская область (код начинается с 54)
        if not region_code.startswith("54") and "новосибирск" not in region_name.lower():
            continue

        if city_filter_norm:
            haystack = f"{region_name} {address_str}".lower().replace("ё", "е")
            if city_filter_norm not in haystack:
                continue

        vac_id = str(row.get("id") or "").strip()
        title = str(row.get("vacancyName") or "").strip()
        if not vac_id or not title:
            continue

        external_id = f"trudvsem_{vac_id}"
        employer_name = str(row.get("fullCompanyName") or "").strip()
        settlement_name = extract_settlement_from_address(address_str)

        settlement, _ = Settlement.objects.get_or_create(
            name=settlement_name,
            defaults={"slug": translit_slug(settlement_name)},
        )

        # Пытаемся связать вакансию с предприятием/организацией из каталога
        linked_org = None
        if employer_name:
            clean_emp = re.sub(
                r'(ОБЩЕСТВО С ОГРАНИЧЕННОЙ ОТВЕТСТВЕННОСТЬЮ|АКЦИОНЕРНОЕ ОБЩЕСТВО|ООО|АО|ПАО|ЗАО|ИП|МБОУ|МКДОУ|ГБУЗ|["«»])',
                "",
                employer_name,
                flags=re.IGNORECASE,
            ).strip()
            if len(clean_emp) >= 4:
                linked_org = Organization.objects.filter(
                    settlement=settlement,
                    name__icontains=clean_emp[:25],
                ).first()

        salary_from = parse_salary(row.get("salaryMin"))
        salary_to = parse_salary(row.get("salaryMax"))

        # Собираем полное описание из колонок CSV
        parts = []
        resp_text = re.sub(r"<[^>]+>", " ", str(row.get("responsibilities") or "")).strip()
        req_text = re.sub(r"<[^>]+>", " ", str(row.get("requirements") or row.get("positionRequirements") or "")).strip()
        qual_text = re.sub(r"<[^>]+>", " ", str(row.get("qualifications") or "")).strip()
        benefit_text = re.sub(r"<[^>]+>", " ", str(row.get("otherVacancyBenefit") or "")).strip()

        if resp_text:
            parts.append(f"Обязанности:\n{resp_text}")
        if req_text:
            parts.append(f"Требования:\n{req_text}")
        if qual_text and qual_text != req_text:
            parts.append(f"Квалификация:\n{qual_text}")
        if benefit_text:
            parts.append(f"Условия и бонусы:\n{benefit_text}")

        description = "\n\n".join(parts) or "Подробности уточняйте по телефону."

        phone = extract_phone_from_contact_list(row.get("contactList", ""))
        schedule = str(row.get("scheduleType") or "").strip()
        busy = str(row.get("busyType") or "").strip()

        defaults = {
            "title": title[:255],
            "settlement": settlement,
            "organization": linked_org,
            "employer_name": employer_name[:255],
            "employment_type": map_employment_type(schedule, busy),
            "salary_from": salary_from,
            "salary_to": salary_to,
            "description": description,
            "schedule": f"{schedule} ({busy})".strip(" ()")[:150],
            "address": address_str[:300],
            "phone": phone[:100],
            "contact_person": str(row.get("contactPerson") or "")[:150],
            "source_url": str(row.get("vacancyUrl") or "")[:200],
            "source": "trudvsem",
        }

        obj, created = Vacancy.objects.get_or_create(
            external_id=external_id,
            defaults={
                **defaults,
                "slug": translit_slug(title, vac_id[:8]),
                "is_published": auto_publish,
            },
        )

        if not created:
            for field, value in defaults.items():
                setattr(obj, field, value)
            obj.save()
            updated_count += 1
        else:
            created_count += 1

    return {
        "scanned": scanned_count,
        "created": created_count,
        "updated": updated_count,
    }
