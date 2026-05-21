from rest_framework import serializers
from core.models.terms_and_conditions import TermsAndCondition


class TermsAndConditionSerializer(serializers.ModelSerializer):

    class Meta:
        model = TermsAndCondition
        fields = "__all__"
        read_only_fields = ['version']