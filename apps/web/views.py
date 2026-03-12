from django.views.generic import TemplateView


class AppView(TemplateView):
    template_name = "web/index.html"
