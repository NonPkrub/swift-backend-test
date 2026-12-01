from django_filters import rest_framework as filters

from apis.models import Classroom, School, Student, Teacher


class SchoolFilter(filters.FilterSet):
    name = filters.CharFilter(lookup_expr="icontains")

    class Meta:
        model = School
        fields = ["name"]


class ClassroomFilter(filters.FilterSet):
    class Meta:
        model = Classroom
        fields = ["school"]


class TeacherFilter(filters.FilterSet):
    # A teacher's school comes through their classrooms (ADR 0001); distinct because
    # a teacher with two rooms in one school would otherwise be listed twice.
    school = filters.ModelChoiceFilter(
        field_name="classrooms__school", queryset=School.objects.all(), distinct=True
    )
    classroom = filters.ModelChoiceFilter(
        field_name="classrooms", queryset=Classroom.objects.all()
    )
    first_name = filters.CharFilter(lookup_expr="icontains")
    last_name = filters.CharFilter(lookup_expr="icontains")

    class Meta:
        model = Teacher
        fields = ["school", "classroom", "first_name", "last_name", "gender"]


class StudentFilter(filters.FilterSet):
    # A student has at most one classroom, so this join can't repeat a student.
    school = filters.ModelChoiceFilter(
        field_name="classroom__school", queryset=School.objects.all()
    )
    first_name = filters.CharFilter(lookup_expr="icontains")
    last_name = filters.CharFilter(lookup_expr="icontains")

    class Meta:
        model = Student
        fields = ["school", "classroom", "first_name", "last_name", "gender"]
