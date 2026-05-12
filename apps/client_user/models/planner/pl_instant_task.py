from django.db import models
from core.models.user.users import User
from apps.client_user.models.planner.pl_team_mas import TeamsMasModel
from apps.client_user.models.Common.buyer import BuyerMas
from apps.client_user.models.Common.buyer import BuyerMas


class PlInstantTaskModel(models.Model):

    instant_no = models.IntegerField()
    assign_date = models.DateField()

    assignee_user = models.ForeignKey(User, on_delete=models.PROTECT,null=True, blank=True,related_name="assign_user")
    user = models.ForeignKey(User, on_delete=models.PROTECT,null=True, blank=True,related_name="user")


    team = models.ForeignKey(TeamsMasModel, on_delete=models.PROTECT,null=True, blank=True,related_name="team")
    buyer = models.ForeignKey(BuyerMas, on_delete=models.PROTECT,null=True, blank=True,related_name="buyer")

    buyer_style_no = models.CharField(max_length=255)

    instant_style_id = models.IntegerField()
    activity_id = models.IntegerField()

    st_date = models.DateField()
    end_date = models.DateField()

    assign_dept_id = models.IntegerField()

    no_of_pcs = models.IntegerField()

    approved = models.IntegerField()
    plan_user_id = models.IntegerField()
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