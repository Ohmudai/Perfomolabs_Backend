from django.db import models

from apps.client_user.models.Common.company import CompanyMas
from apps.client_user.models.Common.gray_fabric_type import GrayFabricTypeMas
from apps.client_user.models.Common.finish_fabric import FinishFabricMas
from apps.client_user.models.Common.fabric_type import FabricTypeMas
from apps.client_user.models.Common import CurrencyMas
from apps.client_user.models.Common.order_style_no import OrderStyleNoMas
from apps.client_user.models.Common.style_type import StyleTypeMas
from apps.client_user.models.Common.season import SeasonMas
from apps.client_user.models.Common.company_accounts import CompanyAccountsMas
from apps.client_user.models.Common.buyer_style_no import BuyerStyleNoMas
from apps.client_user.models.Common.marketing_manager_mas import MarketingManagerMas
from apps.client_user.models.Common.merchandiser_mas import MerchantMas

# TODO: confirm import paths for these if different
from apps.client_user.models.Common.buyer import BuyerMas
from apps.client_user.models.Common.buyer_dept import BuyerDeptMas



class CbrEntry(models.Model):

    # ── Row 1: Style, MM, Merchant, Buyer ────────────────────
    style = models.ForeignKey(OrderStyleNoMas, on_delete=models.RESTRICT, db_column="style_id", related_name="cbr_entries")   
    mm = models.ForeignKey(MarketingManagerMas, on_delete=models.RESTRICT, db_column="mm_id", related_name="cbr_entries")
    merchant = models.ForeignKey(MerchantMas, on_delete=models.RESTRICT, db_column="merchant_id", related_name="cbr_entries")
    buyer = models.ForeignKey(BuyerMas, on_delete=models.RESTRICT, db_column="buyer_id", related_name="cbr_entries")

    # ── Row 2: Dates, Month ──────────────────────────────────
    ord_rec_date = models.DateField()
    order_entry_date = models.DateField(null=True, blank=True)
    ex_factory_date = models.DateField()
    month = models.DateField(null=True, blank=True)

    # ── Row 3: Dept, Shipment, Pattern Ref, Description ──────
    buyer_dept = models.ForeignKey(BuyerDeptMas, on_delete=models.RESTRICT, db_column="buyer_dept_id", related_name="cbr_entries")
    shipment_via = models.CharField(max_length=255)           # sea / air / road_ways
    pattern_ref_no = models.CharField(max_length=255, blank=True)
    desc = models.CharField(max_length=255, blank=True)

    # ── Row 4: Style Type, Season, Fabric Type, Embellishment ─
    style_type = models.ForeignKey(StyleTypeMas, on_delete=models.RESTRICT, db_column="style_type_id", related_name="cbr_entries")
    season = models.ForeignKey(SeasonMas, on_delete=models.RESTRICT, db_column="season_id", related_name="cbr_entries",null=True, blank=True)
    fabric_type_id = models.CharField(max_length=255, blank=True)   # multi-select stored as comma-separated / JSON
    emplishment_id = models.CharField(max_length=255, blank=True)   # multi-select stored as comma-separated / JSON

    # ── Row 5: Currency, CC Value, SAM, Order Qty ────────────
    currency = models.ForeignKey(CurrencyMas, on_delete=models.RESTRICT, db_column="currency_id", related_name="cbr_entries")
    cc_value = models.DecimalField(max_digits=10, decimal_places=3)
    approx_sam = models.FloatField(null=True, blank=True)
    order_qty = models.IntegerField()

    # ── Row 6: Price, Raw Value, Order Value, Buyer Style No ─
    price = models.DecimalField(max_digits=20, decimal_places=3)
    raw_value = models.DecimalField(max_digits=20, decimal_places=3)
    order_value = models.DecimalField(max_digits=20, decimal_places=3)
    buyer_style = models.ForeignKey(BuyerStyleNoMas, on_delete=models.RESTRICT, null=True, blank=True, db_column="buyer_style_id", related_name="cbr_entries")
    buyer_style_no = models.CharField(max_length=255, blank=True)

    # ── Row 7: Greige Fabric, Greige Fabric Type, Finish Fabric, Booking Accounts ──
    gray_fabric = models.CharField(max_length=255, blank=True)      # stock / purchase / MAKE TO ORDER
    gray_fabric_type = models.ForeignKey(GrayFabricTypeMas, on_delete=models.RESTRICT, null=True, blank=True, db_column="gray_fabric_type_id", related_name="cbr_entries")
    sustain_fab = models.ForeignKey(FinishFabricMas, on_delete=models.RESTRICT, null=True, blank=True, db_column="sustain_fab_id", related_name="cbr_entries")
    booking_acc = models.ForeignKey(CompanyAccountsMas, on_delete=models.RESTRICT, null=True, blank=True, db_column="booking_acc_id", related_name="cbr_entries")

    # ── Row 10: Remarks, Revised Ex-Factory (edit mode only) ─
    remarks = models.CharField(max_length=255, blank=True)
    revised_ex_factory_date = models.DateField(null=True, blank=True)

    cmp = models.ForeignKey(
        CompanyMas,
        on_delete=models.CASCADE,null=True,
        db_column='cmp_id'   # matches your existing MySQL column
    )

    plan = models.ForeignKey(
    'client_user.PlPlanEntryMas',
    on_delete=models.CASCADE,
    null=True, db_column='plan_id')

    # ── Audit ─────────────────────────────────────────────────
    created_time = models.DateTimeField(auto_now_add=True)
    updated_time = models.DateTimeField(auto_now=True)
    created_by = models.CharField(max_length=255)
    updated_by = models.CharField(max_length=255)
    session_id = models.CharField(max_length=255)

    # ── Not in HTML — keep until reviewed ────────────────────
    cbr_no = models.IntegerField()
    allocate_type = models.CharField(max_length=255, blank=True)
    type = models.CharField(max_length=255, blank=True)
    po_type = models.CharField(max_length=255, blank=True)
    p_ref_no = models.CharField(max_length=255, blank=True)
    plan_revised = models.IntegerField(default=0)
    party_id = models.IntegerField(default=0)
    no_of_stitch = models.IntegerField(default=0)
    po_qty = models.IntegerField(default=0)
    cbr_img_url = models.TextField(null=True, blank=True)
    cbr_img = models.BinaryField(null=True, blank=True)
    completed = models.IntegerField(default=0)

    tenant = models.ForeignKey('core.Tenant', on_delete=models.CASCADE, null=True, blank=True)

    class Meta:
        db_table = "cbr_entry"

    def __str__(self):
        return f"CBR #{self.cbr_no} – {self.p_ref_no}"


class CbrEntryEmblishDet(models.Model):
    """
    One row per embellishment item selected in the form.
    HTML columns: name (readonly from master), uom (readonly),
                  per_garment (editable), order_tot_qty (computed readonly).
    plannedqty / pre_allotted_qty / allotted_per are display-only and NOT stored here.
    """
    cbr_entry = models.ForeignKey(
        CbrEntry,
        on_delete=models.CASCADE,
        db_column="cbr_entry_id",
        related_name="emblish_details",
    )
    emblish_mas_id = models.IntegerField(db_column="emblish_mas_id")   # raw int — no master model imported yet
    per_garment = models.IntegerField()
    order_tot_qty = models.IntegerField()
    created_time = models.DateTimeField(auto_now_add=True)
    updated_time = models.DateTimeField(auto_now=True)
    created_by = models.CharField(max_length=255)
    updated_by = models.CharField(max_length=255)
    session_id = models.CharField(max_length=255)

    tenant = models.ForeignKey('core.Tenant', on_delete=models.CASCADE, null=True, blank=True)

    class Meta:
        db_table = "cbr_entry_emblish_det"

    def __str__(self):
        return f"Emblish detail for CBR Entry #{self.cbr_entry_id}"