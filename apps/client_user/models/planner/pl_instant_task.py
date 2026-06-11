from django.db import models
from core.models.user.users import User
from apps.client_user.models.planner.pl_team_mas import TeamsMasModel
from apps.client_user.models.Common.buyer import BuyerMas
from apps.client_user.models.planner.pl_instant_style_mas import InstantStyleMasModel
from apps.client_user.models.planner.pl_instant_template_mas import PlInstantTemplateMas
from apps.client_user.models.Common.company import CompanyMas



class PlInstantTaskMasModel(models.Model):

    instant_no = models.IntegerField()
    assign_date = models.DateField()
    st_date = models.DateField(null=True, blank=True)
    end_date = models.DateField(null=True, blank=True)
    no_of_pcs = models.IntegerField()

    team = models.ForeignKey(TeamsMasModel, on_delete=models.PROTECT,null=True, blank=True)
    buyer = models.ForeignKey(BuyerMas, on_delete=models.PROTECT,null=True, blank=True)
    instant_style = models.ForeignKey(InstantStyleMasModel, on_delete=models.PROTECT,null=True, blank=True)
    template = models.ForeignKey(PlInstantTemplateMas, on_delete=models.PROTECT,null=True, blank=True)
    assignee = models.ForeignKey(User, on_delete=models.PROTECT,null=True, blank=True, related_name="pl_assignee")
    
    tenant        = models.ForeignKey('core.Tenant', on_delete=models.CASCADE, null=True, blank=True)
    
    approved = models.IntegerField(default=0)

    
    cmp = models.ForeignKey(CompanyMas, on_delete=models.PROTECT,null=True, blank=True)

    completed = models.CharField(max_length=255, blank=True)
    buyer_status = models.CharField(max_length=255, blank=True)
    remarks = models.CharField(max_length=255, blank=True)
    cc_no = models.CharField(max_length=100, blank=True)

    created_time = models.DateTimeField(auto_now_add=True) 
    updated_time = models.DateTimeField(auto_now=True)

    created_by = models.CharField(max_length=255,blank=True)
    updated_by = models.CharField(max_length=255,blank=True)


    class Meta:
        db_table = 'pl_instant_task_mas'

    def __str__(self):
        return f"{self.id} - {self.instant_no}"