from rest_framework import serializers
from apps.client_user.models.fabric.mes_cutting_issue_line_mas import MesCuttingIssueLineMasModel
from apps.client_user.models.fabric.mes_cutting_issue_line_det import MesCuttingIssueLineDetModel

class MesCuttingIssueLineMasSerializer(serializers.ModelSerializer):

    class Meta:
        model = MesCuttingIssueLineMasModel
        fields = "__all__"


class MesCuttingIssueLineDetSerializer(serializers.ModelSerializer):

    class Meta:
        model = MesCuttingIssueLineDetModel
        fields = "__all__"