from rest_framework import serializers

from apis.models import Classroom, School, Student, Teacher


class SchoolSerializer(serializers.ModelSerializer):
    class Meta:
        model = School
        fields = ["id", "name", "short_name", "address"]


class SchoolDetailSerializer(SchoolSerializer):
    # Filled by annotate() in SchoolViewSet.get_queryset.
    classroom_count = serializers.IntegerField(read_only=True)
    teacher_count = serializers.IntegerField(read_only=True)
    student_count = serializers.IntegerField(read_only=True)

    class Meta(SchoolSerializer.Meta):
        fields = [
            *SchoolSerializer.Meta.fields,
            "classroom_count",
            "teacher_count",
            "student_count",
        ]


class PersonSummarySerializer(serializers.Serializer):
    """Read-only summary of a Teacher or Student, nested in Classroom detail."""

    id = serializers.IntegerField()
    first_name = serializers.CharField()
    last_name = serializers.CharField()
    gender = serializers.CharField()


class ClassroomSerializer(serializers.ModelSerializer):
    class Meta:
        model = Classroom
        fields = ["id", "school", "grade", "room"]


class ClassroomDetailSerializer(ClassroomSerializer):
    teachers = PersonSummarySerializer(many=True, read_only=True)
    students = PersonSummarySerializer(many=True, read_only=True)

    class Meta(ClassroomSerializer.Meta):
        fields = [*ClassroomSerializer.Meta.fields, "teachers", "students"]


class TeacherSerializer(serializers.ModelSerializer):
    # Writes and list reads use classroom ids.
    class Meta:
        model = Teacher
        fields = ["id", "first_name", "last_name", "gender", "classrooms"]


class TeacherDetailSerializer(TeacherSerializer):
    classrooms = ClassroomSerializer(many=True, read_only=True)


class StudentSerializer(serializers.ModelSerializer):
    # Writes and list reads use the classroom id (or null).
    class Meta:
        model = Student
        fields = ["id", "first_name", "last_name", "gender", "classroom"]


class StudentDetailSerializer(StudentSerializer):
    classroom = ClassroomSerializer(read_only=True)
