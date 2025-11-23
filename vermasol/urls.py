# myproject/urls.py
from django.contrib import admin
from django.urls import path
from vermasol import views  # if your app name is vermasol


urlpatterns = [
    path("admin/", admin.site.urls),
    path("stores/", views.store_list, name="store_list"),
    path("employees/", views.employee_list, name="employee_list"),
    # path("employees/create/", views.employee_create, name="employee_create"),
    path("stores/employee/<int:store_id>/", views.store_detail, name="store_detail"),
    path("stores/categories/<int:store_id>/", views.category_list_view, name="category_list"),
    path("categories/add/", views.add_category, name="category_add"),
    # path('stores/products/<int:store_id>', views.product_list, name='product_list'),
    path('stores/products/<int:store_id>/', views.product_list, name='product_list'),
    path('stores/sells/<int:store_id>/', views.sell_list, name='sell_list'),
    path('sells/<int:sell_id>/', views.sell_detail, name='sell-detail'),
    path('stores/payments/<int:store_id>/', views.payment_list, name='payment_list'),
    path('payments/<int:payment_id>/', views.payment_detail, name='payment-detail'),
    path('payment/create/', views.payment_create, name='payment_create'),
    path("sell/", views.sell_list, name="sell_list"),
    path("emi/<int:store_id>/", views.emi_detail, name="emi_detail"),
    path("emi/<int:store_id>/<int:payment_id>/", views.emi_detail, name="emi_detail"),
    path("emi/pay/<int:emi_id>/", views.pay_emi, name="pay_emi"),

    path('emi/update-status/<int:emi_id>/', views.update_emi_status, name='update_emi_status'),



    path('update-emi-status/', views.update_emi_status, name='update_emi_status'),

]
