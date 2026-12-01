from rest_framework import serializers

from apis.models import Classroom, School


class SchoolSerializer(serializers.ModelSerializer):
    class Meta:
        model = School
        fields = ["id", "name", "short_name", "address"]


class SchoolDetailSerializer(SchoolSerializer):
    # Filled by annotate() in SchoolViewSet.get_queryset.
    classroom_count = serializers.IntegerField(read_only=True)

    class Meta(SchoolSerializer.Meta):
        fields = [*SchoolSerializer.Meta.fields, "classroom_count"]


class ClassroomSerializer(serializers.ModelSerializer):
    class Meta:
        model = Classroom
        fields = ["id", "school", "grade", "room"]
