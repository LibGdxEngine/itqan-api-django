from django.urls import path
from .views import PurchaseListCreateView, RedeemCodeView

urlpatterns = [
    path("me/purchases/", PurchaseListCreateView.as_view(), name="my-purchases"),
    path("redeem/", RedeemCodeView.as_view(), name="redeem-code"),
]
