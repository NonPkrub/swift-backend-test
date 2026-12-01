from django.core.validators import MaxValueValidator, MinValueValidator
from django.db import models


class School(models.Model):
    name = models.CharField(max_length=255)
    short_name = models.CharField(max_length=50, unique=True)
    address = models.TextField(blank=True)

    def __str__(self):
        return self.short_name


class Classroom(models.Model):
    school = models.ForeignKey(
        School, on_delete=models.CASCADE, related_name="classrooms"
    )
    grade = models.PositiveSmallIntegerField(
        validators=[MinValueValidator(1), MaxValueValidator(12)]
    )
    room = models.PositiveSmallIntegerField(validators=[MinValueValidator(1)])

    class Meta:
        constraints = [
            models.UniqueConstraint(
                fields=["school", "grade", "room"], name="unique_classroom_per_school"
            )
        ]

    def __str__(self):
        return f"{self.school} {self.grade}/{self.room}"


class Person(models.Model):
    class Gender(models.TextChoices):
        MALE = "male"
        FEMALE = "female"
        OTHER = "other"

    first_name = models.CharField(max_length=100)
    last_name = models.CharField(max_length=100)
    gender = models.CharField(max_length=10, choices=Gender.choices)

    class Meta:
        abstract = True

    def __str__(self):
        return f"{self.first_name} {self.last_name}"


class Teacher(Person):
    classrooms = models.ManyToManyField(Classroom, related_name="teachers", blank=True)


class Student(Person):
    classroom = models.ForeignKey(
        Classroom,
        on_delete=models.SET_NULL,
        null=True,
        blank=True,
        related_name="students",
    )
