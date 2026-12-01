from django.urls import include, path
from rest_framework.routers import DefaultRouter

from apis.views.v1.school import SchoolViewSet

router = DefaultRouter()
router.register("schools", SchoolViewSet)

api_v1_urls = (router.urls, "v1")

urlpatterns = [path("v1/", include(api_v1_urls))]
