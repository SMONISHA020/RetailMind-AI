from rest_framework import generics

from .models import (
    AgentConversation,
    BusinessReport,
    Customer,
    Order,
    Prediction,
    Product,
    Sale,
)
from .serializers import (
    AgentConversationSerializer,
    BusinessReportSerializer,
    CustomerSerializer,
    OrderSerializer,
    PredictionSerializer,
    ProductSerializer,
    SaleSerializer,
)


class CustomerListCreate(generics.ListCreateAPIView):
    queryset = Customer.objects.all()
    serializer_class = CustomerSerializer


class CustomerDetail(generics.RetrieveUpdateDestroyAPIView):
    queryset = Customer.objects.all()
    serializer_class = CustomerSerializer


class ProductListCreate(generics.ListCreateAPIView):
    queryset = Product.objects.all()
    serializer_class = ProductSerializer


class ProductDetail(generics.RetrieveUpdateDestroyAPIView):
    queryset = Product.objects.all()
    serializer_class = ProductSerializer


class OrderListCreate(generics.ListCreateAPIView):
    queryset = Order.objects.all()
    serializer_class = OrderSerializer


class OrderDetail(generics.RetrieveUpdateDestroyAPIView):
    queryset = Order.objects.all()
    serializer_class = OrderSerializer


class SaleListCreate(generics.ListCreateAPIView):
    queryset = Sale.objects.all()
    serializer_class = SaleSerializer


class SaleDetail(generics.RetrieveUpdateDestroyAPIView):
    queryset = Sale.objects.all()
    serializer_class = SaleSerializer


class PredictionListCreate(generics.ListCreateAPIView):
    queryset = Prediction.objects.all()
    serializer_class = PredictionSerializer


class PredictionDetail(generics.RetrieveUpdateDestroyAPIView):
    queryset = Prediction.objects.all()
    serializer_class = PredictionSerializer


class AgentConversationListCreate(generics.ListCreateAPIView):
    queryset = AgentConversation.objects.all()
    serializer_class = AgentConversationSerializer


class AgentConversationDetail(generics.RetrieveUpdateDestroyAPIView):
    queryset = AgentConversation.objects.all()
    serializer_class = AgentConversationSerializer


class BusinessReportListCreate(generics.ListCreateAPIView):
    queryset = BusinessReport.objects.all()
    serializer_class = BusinessReportSerializer


class BusinessReportDetail(generics.RetrieveUpdateDestroyAPIView):
    queryset = BusinessReport.objects.all()
    serializer_class = BusinessReportSerializer


from rest_framework.decorators import api_view, permission_classes
from rest_framework.permissions import IsAuthenticated
from rest_framework.response import Response

from agents.tools import retrieve_business_analytics


@api_view(["GET"])
@permission_classes([IsAuthenticated])
def dashboard_summary(request):
    return Response(retrieve_business_analytics())
