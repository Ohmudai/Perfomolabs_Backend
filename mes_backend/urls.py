"""
URL configuration for mes_backend project.

The urlpatterns list routes URLs to views. For more information please see:
    https://docs.djangoproject.com/en/5.1/topics/http/urls/
Examples:
Function views
    1. Add an import:  from my_app import views
    2. Add a URL to urlpatterns:  path('', views.home, name='home')
Class-based views
    1. Add an import:  from other_app.views import Home
    2. Add a URL to urlpatterns:  path('', Home.as_view(), name='home')
Including another URLconf
    1. Import the include() function: from django.urls import include, path
    2. Add a URL to urlpatterns:  path('blog/', include('blog.urls'))
"""
from django.contrib import admin
from django.urls import path

from core.api.admin_auth_api import AdminLoginAPI, AdminRefreshTokenAPI
from core.api.user_auth_api import UserLoginAPI, UserRefreshTokenAPI, UserSessionCheckAPI
from core.api.unified_auth_api import UnifiedLoginAPI
from core.api.logout_api import AdminLogoutAPI, UserLogoutAPI
from core.api.admin_password_api import (
    AdminForgetPasswordAPI,
    AdminResetPasswordAPI,
    AdminChangePasswordAPI,
)
from core.api.user_password_api import (
    UserForgetPasswordAPI,
    UserResetPasswordAPI,
    UserChangePasswordAPI,
)
from apps.client_user.api.common.masters import CompanyListCreateAPI, CompanyDetailAPI

from apps.client_user.api.fabric.master import FabricGodownMasAPI, FabricGodownMasDetailAPI, GetFabricGodownList,DefectCategoryMasAPI,GetDefectCategoryList,DefectCategoryMasDetailAPI,DefectMasAPI,GetDefectList,DefectMasDetailAPI,RackMasAPI,GetRackList,RackMasDetailAPI
from apps.voice_assistant.views import VoiceExecuteAPI
# from apps.client_user.api.common.masters import company_list_create, company_detail
from apps.client_user.api.common.masters import CompanyListCreateAPI, CompanyDetailAPI, ColorListCreateAPI, ColorDetailAPI, SizeListCreateAPI, SizeDetailAPI, SizeGroupListCreateAPI, SizeGroupDetailAPI, PartyListCreateAPI, PartyDetailAPI, CurrencyListCreateAPI, CurrencyDetailAPI

from apps.client_user.api.fabric.master import FabricGodownMasAPI, FabricGodownMasDetailAPI, GetFabricGodownList
from apps.client_user.api.fabric.fab_grn import getFabGrnListApi

# from apps.client_user.api.fabric.fab_grn import getFabricGrn
from apps.client_user.api.fabric.fab_grn import getGrnDetails, updateGrnDetails,  getGrnRolls

from apps.client_user.api.fabric.qc_insepction import get_inspection_init,save_inspection,FabricInsepctionDetailAPI

from apps.client_user.api.fabric.bundle_qc_insepction import get_cutting_inspection_init,save_cutting_inspection,CuttingInsepctionDetailAPI


urlpatterns = [
    # Django Admin Panel
    path("django-admin/", admin.site.urls),

    # Unified Login (Single endpoint for all user types)
    path("api/login/", UnifiedLoginAPI.as_view(), name="unified-login"),

    # Admin Auth
    path("api/admin/login/", AdminLoginAPI.as_view(), name="admin-login"),
    path("api/admin/logout/", AdminLogoutAPI.as_view(), name="admin-logout"),

    # User Auth
    path("api/user/login/", UserLoginAPI.as_view(), name="user-login"),
    path("api/user/logout/", UserLogoutAPI.as_view(), name="user-logout"),

    # refresh tokens
    path("api/admin/refresh-token/", AdminRefreshTokenAPI.as_view()),
    path("api/user/refresh-token/", UserRefreshTokenAPI.as_view()),
    
    # Session check (for detecting logged in elsewhere)
    # path("api/user/session-check/", UserSessionCheckAPI.as_view()),

    # Password management
    path("api/admin/forgetpassword/", AdminForgetPasswordAPI.as_view()),
    path("api/admin/reset-password/", AdminResetPasswordAPI.as_view()),
    path("api/admin/change-password/", AdminChangePasswordAPI.as_view()),

    path("api/user/forgetpassword/", UserForgetPasswordAPI.as_view()),
    path("api/user/reset-password/", UserResetPasswordAPI.as_view()),
    path("api/user/change-password/", UserChangePasswordAPI.as_view()),

    # Company Master
    path("api/company/", CompanyListCreateAPI.as_view(), name="company-list-create"),
    path("api/company/<int:pk>/", CompanyDetailAPI.as_view(), name="company-detail"),

    # Color Master
    path("api/color/", ColorListCreateAPI.as_view(), name="color-list-create"),
    path("api/color/<int:pk>/", ColorDetailAPI.as_view(), name="color-detail"),


    # fabric masters
    # fabric masters
    
    path("api/fabric-godown", FabricGodownMasAPI.as_view()),
    path("api/fabric-godown/list", GetFabricGodownList.as_view()),
    path("api/fabric-godown/<int:id>/", FabricGodownMasDetailAPI.as_view()),

    # fabric masters
    # fabric masters


    # common masters
    # common masters


    # Size Master
    path("api/size/", SizeListCreateAPI.as_view(), name="size-list-create"),
    path("api/size/<int:pk>/", SizeDetailAPI.as_view(), name="size-detail"),

    # Size Group Master
    path("api/size-group/", SizeGroupListCreateAPI.as_view(), name="size-group-list-create"),
    path("api/size-group/<int:pk>/", SizeGroupDetailAPI.as_view(), name="size-group-detail"),

    # Party Master
    path("api/party/", PartyListCreateAPI.as_view(), name="party-list-create"),
    path("api/party/<int:pk>/", PartyDetailAPI.as_view(), name="party-detail"),

    # Currency Master
    path("api/currency/", CurrencyListCreateAPI.as_view(), name="currency-list-create"),
    path("api/currency/<int:pk>/", CurrencyDetailAPI.as_view(), name="currency-detail"),

    # common masters
    # common masters

    # fabric_trans
    # fabric_trans

# eliminated from module

    # path("api/fab_po/list/", getFabPoListApi.as_view()), 
    # path("api/fab_po/info/<int:fab_po_id>/", FabPoDetails.as_view()),
    
# eliminated from module


    path("api/fab_grn/list/", getFabGrnListApi.as_view()),
    path("api/fab_grn/<int:fab_grn_id>/", getGrnDetails.as_view()),
    path("api/fab_grn/update/", updateGrnDetails.as_view()),
    path("api/get_grn_rolls/<int:grn_id>/", getGrnRolls.as_view()),

    # Voice Assistant (validation-driven transaction execution)
    path("api/voice/execute/", VoiceExecuteAPI.as_view(), name="voice-execute"),

    # fabric_trans
    # fabric_trans

    #fabric_inspection
    #fabric_inspection

    # urls.py
    path('api/inspection/init/<int:qr_id>/', get_inspection_init),
    path('api/qc_insepction/add/', save_inspection),
    path('api/fabric-report/<int:id>/', FabricInsepctionDetailAPI.as_view()),

    #fabric_inspection
    #Defect Category Master
    #Defect Category Master

    path("api/defect-category", DefectCategoryMasAPI.as_view()),
    path("api/defect-category/list", GetDefectCategoryList.as_view()),
    path("api/defect-category/<int:id>/", DefectCategoryMasDetailAPI.as_view()),



    #Defect Category Master
    #Defect Category Master

    #Defect Master
    #Defect Master

    path("api/defect", DefectMasAPI.as_view()),
    path("api/defect/list", GetDefectList.as_view()),
    path("api/defect/<int:id>/", DefectMasDetailAPI.as_view()),



    #Defect Master
    #Defect Master

    #rack Master
    #rack Master

    path("api/rack", RackMasAPI.as_view()),
    path("api/rack/list", GetRackList.as_view()),
    path("api/rack/<int:id>/", RackMasDetailAPI.as_view()),



    #rack Master
    #rack Master


     #fabric_inspection
    #fabric_inspection

    # urls.py
    path('api/cutting_inspection/init/<int:qr_id>/', get_cutting_inspection_init),
    path('api/qc_cutting_inspection/add/', save_cutting_inspection),
    path('api/cutting-report/<int:id>/', CuttingInsepctionDetailAPI.as_view()),

    #fabric_inspection
]
