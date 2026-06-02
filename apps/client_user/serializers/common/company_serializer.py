from rest_framework import serializers
from apps.client_user.models.Common.company import CompanyMas


class CompanySerializer(serializers.ModelSerializer):
    address2 = serializers.CharField(required=False, allow_blank=True, allow_null=True)
    pan_no = serializers.CharField(required=False, allow_blank=True, allow_null=True)
    phone_no = serializers.CharField(required=False, allow_blank=True, allow_null=True)
    
    class Meta:
        model = CompanyMas
        fields = [
            'id', 'name', 'phone_no', 'address1', 'address2',
            'city', 'state', 'country', 'pan_no', 'gst_in',
            'status', 'created_time', 'updated_time',
            'created_by', 'updated_by'
        ]
        read_only_fields = ['id', 'created_time', 'updated_time']

    def validate(self, data):
        """Check for duplicate name, gst_in, and pan_no."""
        # Get the instance being updated (None for create)
        instance = self.instance
        errors = {}

        # Check duplicate Company Name
        name = data.get('name', '').strip() if data.get('name') else ''
        if name:
            query = CompanyMas.objects.filter(name__iexact=name)
            if instance:
                query = query.exclude(pk=instance.pk)
            if query.exists():
                errors['name'] = 'Company with this Company Name already exists.'

        # Check duplicate GST IN
        # gst_in = data.get('gst_in', '').strip() if data.get('gst_in') else ''
        # if gst_in:
        #     query = CompanyMas.objects.filter(gst_in__iexact=gst_in)
        #     if instance:
        #         query = query.exclude(pk=instance.pk)
        #     if query.exists():
        #         errors['gst_in'] = 'Company with this GST IN already exists.'

        # Check duplicate PAN NO
        # pan_no = data.get('pan_no', '').strip() if data.get('pan_no') else ''
        # if pan_no:
        #     query = CompanyMas.objects.filter(pan_no__iexact=pan_no)
        #     if instance:
        #         query = query.exclude(pk=instance.pk)
        #     if query.exists():
        #         errors['pan_no'] = 'Company with this PAN NO already exists.'

        if errors:
            raise serializers.ValidationError(errors)

        return data

