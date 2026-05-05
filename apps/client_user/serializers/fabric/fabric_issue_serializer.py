from rest_framework import serializers
from apps.client_user.models.fabric.fabric_issue  import FabIssueMas, FabIssueChild


class FabIssueChildSerializer(serializers.ModelSerializer):
    class Meta:
        model = FabIssueChild
        fields = '__all__'


class FabIssueMasSerializer(serializers.ModelSerializer):
    rolls = FabIssueChildSerializer(many=True)

    class Meta:
        model = FabIssueMas
        fields = '__all__'