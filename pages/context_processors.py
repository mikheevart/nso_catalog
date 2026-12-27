from .models import Page

def menu_pages(request):
    published = Page.objects.filter(is_published=True)
    return {
        "header_pages": published.filter(show_in_header=True),
        "footer_pages": published.filter(show_in_footer=True),
    }
