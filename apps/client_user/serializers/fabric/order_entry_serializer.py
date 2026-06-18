from rest_framework import serializers
from apps.client_user.models.fabric.order_entry import CbrEntry, CbrEntryEmblishDet


class CbrEntryEmblishDetSerializer(serializers.ModelSerializer):
    class Meta:
        model = CbrEntryEmblishDet
        fields = "__all__"


class CbrEntrySerializer(serializers.ModelSerializer):
    """
    All FK fields declared as IntegerField with _id suffix
    to match the frontend payload directly.
    """

    # ── Row 1 ─────────────────────────────────────────────────
    style_id            = serializers.IntegerField()
    mm_id               = serializers.IntegerField()
    merchant_id         = serializers.IntegerField()
    buyer_id            = serializers.IntegerField()

    # ── Row 3 ─────────────────────────────────────────────────
    buyer_dept_id       = serializers.IntegerField()

    # ── Row 4 ─────────────────────────────────────────────────
    style_type_id       = serializers.IntegerField(required=False, allow_null=True)
    season_id           = serializers.IntegerField(required=False, allow_null=True)

    # ── Row 5 ─────────────────────────────────────────────────
    currency_id         = serializers.IntegerField()

    # ── Row 6 ─────────────────────────────────────────────────
    buyer_style_id      = serializers.IntegerField(required=False, allow_null=True)

    # ── Row 7 ─────────────────────────────────────────────────
    gray_fabric_type_id = serializers.IntegerField(required=False, allow_null=True)
    sustain_fab_id      = serializers.IntegerField(required=False, allow_null=True)
    booking_acc_id      = serializers.IntegerField(required=False, allow_null=True)

    # ── Child rows (write-only, handled in view) ───────────────
    emblish_list        = serializers.ListField(child=serializers.DictField(), required=False, write_only=True)

    # For list page
    # For list page

    
    buyer_name = serializers.CharField(source='buyer.name', read_only=True)
    style_no = serializers.CharField(source='style.name', read_only=True)
    merchant_name = serializers.CharField(source='merchant.name', read_only=True)
    mm_name = serializers.CharField(source='mm.name', read_only=True)
    style_type = serializers.CharField(source='style_type.name', read_only=True)
    buyer_style_no = serializers.CharField(source='buyer_style.name', read_only=True)
    unit = serializers.CharField(source='cmp.name', read_only=True)
    plan_id = serializers.CharField(source='plan.id', read_only=True)

    # For list page

    class Meta:
        model  = CbrEntry
        fields = [
            'buyer_name',
            'plan_id',
            'unit',
            'style_no',
            'style_type',
            'merchant_name',
            'mm_name',
            "id",

            # Row 1
            "style_id",
            "mm_id",
            "merchant_id",
            "buyer_id",

            # Row 2
            "ord_rec_date",
            "order_entry_date",
            "ex_factory_date",
            "month",

            # Row 3
            "buyer_dept_id",
            "shipment_via",
            "pattern_ref_no",
            "desc",

            # Row 4
            "style_type_id",
            "season_id",
            "fabric_type_id",
            "emplishment_id",

            # Row 5
            "currency_id",
            "cc_value",
            "approx_sam",
            "order_qty",

            # Row 6
            "price",
            "raw_value",
            "order_value",
            "buyer_style_id",
            "buyer_style_no",

            # Row 7
            "gray_fabric",
            "gray_fabric_type_id",
            "sustain_fab_id",
            "booking_acc_id",

            # Row 10
            "remarks",
            "revised_ex_factory_date",

            # Audit
            "created_by",
            "updated_by",
            "session_id",

            # Not in HTML
            "cbr_no",
            "allocate_type",
            "type",
            "po_type",
            "p_ref_no",
            "plan_revised",
            "no_of_stitch",
            "po_qty",
            "cbr_img_url",
            "completed",

            # Child rows
            "emblish_list",
        ]
        extra_kwargs = {
            "cbr_no":                  {"required": False, "default": 0},
            "allocate_type":           {"required": False, "default": ""},
            "type":                    {"required": False, "default": ""},
            "po_type":                 {"required": False, "default": ""},
            "p_ref_no":                {"required": False, "default": ""},
            "plan_revised":            {"required": False, "default": 0},
            "no_of_stitch":            {"required": False, "default": 0},
            "po_qty":                  {"required": False, "default": 0},
            "completed":               {"required": False, "default": 0},
            "cbr_img_url":             {"required": False, "allow_null": True},
            "buyer_style_no":          {"required": False, "default": ""},
            "pattern_ref_no":          {"required": False, "default": ""},
            "desc":                    {"required": False, "default": ""},
            "remarks":                 {"required": False, "default": ""},
            "gray_fabric":             {"required": False, "default": ""},
            "fabric_type_id":          {"required": False, "default": ""},
            "emplishment_id":          {"required": False, "default": ""},
            "approx_sam":              {"required": False, "allow_null": True},
            "revised_ex_factory_date": {"required": False, "allow_null": True},
            "order_entry_date":        {"required": False, "allow_null": True},
            "month":                   {"required": False, "allow_null": True},
            "raw_value":               {"required": False, "default": 0},
            "created_by":              {"required": False, "default": ""},
            "updated_by":              {"required": False, "default": ""},
            "session_id":              {"required": False, "default": ""},
        }

    def create(self, validated_data):
        validated_data.pop("emblish_list", None)
        return CbrEntry.objects.create(**validated_data)

    def update(self, instance, validated_data):
        validated_data.pop("emblish_list", None)
        for attr, value in validated_data.items():
            setattr(instance, attr, value)
        instance.save()
        return instance