from rest_framework import generics, permissions
from .models import Purchase
from .serializers import PurchaseSerializer, RegistrationCodeRedeemSerializer


class PurchaseListCreateView(generics.ListCreateAPIView):
    serializer_class = PurchaseSerializer
    permission_classes = [permissions.IsAuthenticated]

    def get_queryset(self):
        # user sees their own purchases
        return Purchase.objects.filter(user=self.request.user).select_related("course")




class RedeemCodeView(generics.CreateAPIView):
    serializer_class = RegistrationCodeRedeemSerializer
    permission_classes = [permissions.IsAuthenticated]