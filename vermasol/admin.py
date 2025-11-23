from django.contrib import admin
from .models import Store, Employee, StoreEmployee,Category,Product,Sell,Payment


# ===============================
# Store Admin
# ===============================
@admin.register(Store)
class StoreAdmin(admin.ModelAdmin):
    list_display = (
        "id",
        "name",
        "lng",
        "lat",
        "contact_number",
        "status",
        "start_date",
        "end_date",
        "opened_date",
        "close_date",
    )
    search_fields = ("name", "contact_number", "status")
    list_filter = ("status", "start_date", "end_date", "opened_date", "close_date")
    ordering = ("id",)


# ===============================
# Employee Admin
# ===============================
@admin.register(Employee)
class EmployeeAdmin(admin.ModelAdmin):
    list_display = (
        "id",
        "name",
        "email",
        "phone",
        "designation",
        "salary",
        "status",
        "start_date",
        "end_date",
        "adhar_number",
        "dob",
    )
    search_fields = ("name", "email", "phone", "adhar_number")
    list_filter = ("status", "designation", "start_date", "end_date")
    ordering = ("id",)


# ===============================
# StoreEmployee (Through Table) Admin
# ===============================
@admin.register(StoreEmployee)
class StoreEmployeeAdmin(admin.ModelAdmin):
    list_display = (
        "id",
        "emp",
        "store",
        "status",
         "is_manager", 
        "start_date",
        "end_date",

    )
    search_fields = ("emp__name", "store__name")
    list_filter = ("status", "start_date", "end_date", "is_manager")
    ordering = ("id",)



@admin.register(Category)
class CategoryAdmin(admin.ModelAdmin):
    list_display = (
        "id",
        "name",
        "parent",
        "created_date",
        "updated_date",
        "created_by",
        "updated_by",
    )
    list_filter = ("created_date", "updated_date", "created_by", "updated_by")
    search_fields = ("name",)
    ordering = ("-created_date",)

    # To make nested categories easier
    autocomplete_fields = ["parent", "created_by", "updated_by"]

    # Optional: show hierarchy in admin
    def get_queryset(self, request):
        return super().get_queryset(request).select_related("parent", "created_by", "updated_by")
    


@admin.register(Product)
class ProductAdmin(admin.ModelAdmin):
    list_display = (
        "id",
        "product_name",
        "product_code",
        "category",
        "store",
        "vendor",
        "quantity",
        "selling_price",
        "in_stock",
        "created",
        "updated",
    )
    search_fields = ("product_name", "product_code", "vendor")
    list_filter = ("in_stock", "store", "category")
    ordering = ("-created",)    


@admin.register(Sell)
class SellAdmin(admin.ModelAdmin):
    list_display = (
        "id", 
        "product", 
        "quantity", 
        "amount", 
        "sell_type", 
        "payment_method", 
        "selling_by", 
        "sell_date"
    )
    list_filter = ("sell_type", "payment_method", "sell_date")
    search_fields = ("product__product_name", "selling_by__username")


@admin.register(Payment)
class PaymentAdmin(admin.ModelAdmin):
    list_display = (
        "id", 
        "product", 
        "sell", 
        "payment_mode", 
        "payment_date"
    )
    list_filter = ("payment_mode", "payment_date")
    search_fields = ("product__product_name", "sell__product__product_name")


