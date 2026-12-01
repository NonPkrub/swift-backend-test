from django_filters import rest_framework as filters

from apis.models import School


class SchoolFilter(filters.FilterSet):
    name = filters.CharFilter(lookup_expr="icontains")

    class Meta:
        model = School
        fields = ["name"]
