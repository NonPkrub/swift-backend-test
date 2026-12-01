from django_filters import rest_framework as filters

from apis.models import Classroom, School


class SchoolFilter(filters.FilterSet):
    name = filters.CharFilter(lookup_expr="icontains")

    class Meta:
        model = School
        fields = ["name"]


class ClassroomFilter(filters.FilterSet):
    class Meta:
        model = Classroom
        fields = ["school"]
