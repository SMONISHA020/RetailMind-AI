from django.db import models
from django_mongodb_backend.fields import ObjectIdField


class Customer(models.Model):
    name = models.CharField(max_length=200)
    email = models.EmailField(unique=True)
    phone = models.CharField(max_length=30, blank=True)
    location = models.CharField(max_length=200, blank=True)
    registration_date = models.DateTimeField(auto_now_add=True)

    class Meta:
        ordering = ['-registration_date']


class UserProfile(models.Model):
    user_id = ObjectIdField(unique=True)
    role = models.CharField(
        max_length=30,
        choices=[('customer', 'Customer'), ('manager', 'Manager'), ('admin', 'Admin')],
        default='customer',
    )

    class Meta:
        ordering = ['role']


class Product(models.Model):
    name = models.CharField(max_length=200)
    category = models.CharField(max_length=100)
    price = models.DecimalField(max_digits=12, decimal_places=2)
    stock_quantity = models.PositiveIntegerField(default=0)
    description = models.TextField(blank=True)

    class Meta:
        ordering = ['name']


class Order(models.Model):
    customer_id = ObjectIdField()
    products_purchased = models.JSONField(default=list)
    total_amount = models.DecimalField(max_digits=12, decimal_places=2)
    status = models.CharField(max_length=30, default='pending')
    order_date = models.DateTimeField(auto_now_add=True)

    class Meta:
        ordering = ['-order_date']


class Sale(models.Model):
    product_id = ObjectIdField()
    quantity_sold = models.PositiveIntegerField()
    revenue = models.DecimalField(max_digits=12, decimal_places=2)
    sale_date = models.DateTimeField(auto_now_add=True)

    class Meta:
        ordering = ['-sale_date']


class Prediction(models.Model):
    prediction_type = models.CharField(max_length=100)
    input_data = models.JSONField(default=dict)
    predicted_result = models.JSONField(default=dict)
    creation_date = models.DateTimeField(auto_now_add=True)

    class Meta:
        ordering = ['-creation_date']


class AgentConversation(models.Model):
    user_id = ObjectIdField()
    messages = models.JSONField(default=list)
    timestamp = models.DateTimeField(auto_now_add=True)

    class Meta:
        ordering = ['-timestamp']


class BusinessReport(models.Model):
    title = models.CharField(max_length=200)
    content = models.TextField()
    creation_date = models.DateTimeField(auto_now_add=True)

    class Meta:
        ordering = ['-creation_date']
