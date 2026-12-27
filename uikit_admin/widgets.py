from django import forms
from django.utils.safestring import mark_safe

class UIkitRichTextWidget(forms.Textarea):
    """Локальный визуальный WYSIWYG-редактор на базе Quill.js для Django Admin."""
    class Media:
        css = {
            "all": ("uikit_admin/quill/quill.snow.css",)
        }
        js = ("uikit_admin/quill/quill.js",)

    def render(self, name, value, attrs=None, renderer=None):
        attrs = attrs or {}
        attrs["hidden"] = True
        textarea_html = super().render(name, value, attrs, renderer)
        field_id = attrs.get("id", f"id_{name}")
        editor_id = f"{field_id}_quill_editor"

        script = f"""
        <div class="uk-background-default uk-border-rounded">
            <div id="{editor_id}" style="min-height: 220px; font-size: 15px;">{value or ''}</div>
        </div>
        <script>
            document.addEventListener("DOMContentLoaded", function() {{
                const textarea = document.getElementById("{field_id}");
                const quill = new Quill("#{editor_id}", {{
                    theme: "snow",
                    modules: {{
                        toolbar: [
                            [{{ "header": [2, 3, false] }}],
                            ["bold", "italic", "underline", "strike"],
                            [{{ "list": "ordered" }}, {{ "list": "bullet" }}],
                            ["link", "blockquote", "clean"]
                        ]
                    }}
                }});
                quill.on("text-change", function() {{
                    textarea.value = quill.root.innerHTML;
                }});
            }});
        </script>
        """
        return mark_safe(textarea_html + script)
