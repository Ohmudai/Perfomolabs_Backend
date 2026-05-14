from rest_framework import serializers
from core.models.user.users import User

from apps.client_user.models.planner.pl_company_config import PlCmpConfigModel



class PlCompanyConfigSerializer(serializers.ModelSerializer):

    cmp_name = serializers.CharField(
        source='cmp.name',
        read_only=True
    )

    first_activity = serializers.CharField(
    source='first_activity_id' )

    outward_person = serializers.CharField(
    source='outward_person_id' )

    class Meta:
        model = PlCmpConfigModel
        fields = ['id', 'std_shift_mins', 'cmp', 'first_activity', 'outward_person', 'tenant', 'cmp_name','weekly_holiday']


    def create(self, validated_data):
        
        config = PlCmpConfigModel.objects.create(**validated_data)        
     
        return config
    

    def update(self, instance, validated_data):

        for attr, value in validated_data.items():
            setattr(instance, attr, value)
        instance.save()

        return instance