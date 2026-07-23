from rest_framework import serializers
from recognition.models import RecognitionLog, UnknownPerson, NewFace


class RecognitionLogSerializer(serializers.ModelSerializer):
    student_name = serializers.CharField(source="student.full_name", read_only=True, allow_null=True)
    camera_name = serializers.CharField(source="camera.name", read_only=True, allow_null=True)

    class Meta:
        model = RecognitionLog
        fields = "__all__"


class UnknownPersonSerializer(serializers.ModelSerializer):
    camera_name = serializers.CharField(source="camera.name", read_only=True, allow_null=True)

    class Meta:
        model = UnknownPerson
        fields = "__all__"


class NewFaceSerializer(serializers.ModelSerializer):
    camera_name = serializers.CharField(source="camera.name", read_only=True, allow_null=True)

    class Meta:
        model = NewFace
        fields = "__all__"
