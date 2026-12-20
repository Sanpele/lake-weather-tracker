"""
URL configuration for the backend.

The `urlpatterns` list routes URLs to views. For more information please see:
    https://docs.djangoproject.com/en/6.0/topics/http/urls/
Examples:
Function views
    1. Add an import:  from my_app import views
    2. Add a URL to urlpatterns:  path('', views.home, name='home')
Class-based views
    1. Add an import:  from other_app.views import Home
    2. Add a URL to urlpatterns:  path('', Home.as_view(), name='home')
Including another URLconf
    1. Import the include() function: from django.urls import include, path
    2. Add a URL to urlpatterns:  path('blog/', include('blog.urls'))
"""

from django.contrib import admin
from django.urls import path

from weather_tracker.api.views import DailyConditionsView, ScrapeView

urlpatterns = [
    path("admin/", admin.site.urls),
    path("scrape/", ScrapeView.as_view()),
    path("daily-conditions/", DailyConditionsView.as_view()),
    # The old paths, until the frontend and scheduled scrape have moved over (#102)
    path("weather/", ScrapeView.as_view()),
    path("weather-report/", DailyConditionsView.as_view()),
]
