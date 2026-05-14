from django.db import models
from core.models.user.users import User
from apps.client_user.models.planner.pl_team_mas import TeamsMasModel
from apps.client_user.models.Common.buyer import BuyerMas
from apps.client_user.models.planner.pl_instant_style_mas import InstantStyleMasModel
from apps.client_user.models.Common.activity_mas import ActivityMas
from apps.client_user.models.Common.responsibility_mas import ResponsibilityMas


class PlInstantTaskModel(models.Model):

    instant_no = models.IntegerField()
    assign_date = models.DateField()

    assignee_user = models.ForeignKey(User, on_delete=models.PROTECT,null=True, blank=True,related_name="it_assign_user")
    user = models.ForeignKey(User, on_delete=models.PROTECT,null=True, blank=True,related_name="it_user")


    team = models.ForeignKey(TeamsMasModel, on_delete=models.PROTECT,null=True, blank=True)
    buyer = models.ForeignKey(BuyerMas, on_delete=models.PROTECT,null=True, blank=True)
    instant_style = models.ForeignKey(InstantStyleMasModel, on_delete=models.PROTECT,null=True, blank=True)
    activity = models.ForeignKey(ActivityMas, on_delete=models.PROTECT,null=True, blank=True)
    assign_dept = models.ForeignKey(ResponsibilityMas, on_delete=models.PROTECT,null=True, blank=True)
    assign_dept = models.ForeignKey(ResponsibilityMas, on_delete=models.PROTECT,null=True, blank=True)
    
    plan_user = models.ForeignKey(User, on_delete=models.PROTECT,null=True, blank=True,related_name="it_plan_user")


    st_date = models.DateField()
    end_date = models.DateField()

    no_of_pcs = models.IntegerField()

    approved = models.IntegerField()
    revised_id = models.IntegerField()

    completed = models.CharField(max_length=255)
    buyer_status = models.CharField(max_length=255)

    cc_no = models.CharField(max_length=255)
    cc_buyer_style_id = models.IntegerField()

    remarks = models.CharField(max_length=255)

    created_time = models.DateTimeField(auto_now_add=True) 
    updated_time = models.DateTimeField(auto_now=True)

    created_by = models.CharField(max_length=255)
    updated_by = models.CharField(max_length=255)


    class Meta:
        db_table = 'tr_instant_task'

    def __str__(self):
        return f"{self.id} - {self.instant_no}"