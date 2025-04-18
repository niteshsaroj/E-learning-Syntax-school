from django.urls import path
from . import views
from .views import syntax_store

urlpatterns = [
    path('', views.shop_view, name='shop'),
    path('syntax/', views.syntax_store, name='syntax_store'), 
    path('purchase/<int:item_id>/', views.purchase_item, name='purchase_item'),
    path('inventory/', views.inventory_view, name='inventory'),
]
