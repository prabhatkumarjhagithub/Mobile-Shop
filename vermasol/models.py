   
from django.db import models
from django.contrib.auth.models import User  
from django.utils import timezone


# ==========================
# Store Model
# ==========================
class Store(models.Model):
    STATUS_CHOICES = [
        ('start', 'Start'),
        ('end', 'End'),
        ('opened', 'Opened'),
        ('closed', 'Closed'),
    ]

    id = models.AutoField(primary_key=True)  
    name = models.CharField(max_length=255)
    lng = models.DecimalField(max_digits=9, decimal_places=6, null=True, blank=True)  # longitude
    lat = models.DecimalField(max_digits=9, decimal_places=6, null=True, blank=True)  # latitude
    contact_number = models.CharField(max_length=20, null=True, blank=True)
    status = models.CharField(max_length=10, choices=STATUS_CHOICES, default='start')
    start_date = models.DateField(null=True, blank=True)
    end_date = models.DateField(null=True, blank=True)
    opened_date = models.DateField(null=True, blank=True)
    close_date = models.DateField(null=True, blank=True)

    def __str__(self):
        return self.name
    


# ==========================
# Employee Model
# ==========================
class Employee(models.Model):
    STATUS_CHOICES = [
        ('active', 'Active'),
        ('inactive', 'Inactive'),
        ('notice', 'Serving Notice Period'),
    ]

    DESIGNATION_CHOICES = [
        ('mobilesell', 'Mobile Salesman'),
        ('reparing', 'Repair Salesman'),
        ('acessories', 'Accessories Salesman'),
        ('storemanager','Store Manager'),
    ]

    Store = models.ManyToManyField(Store, through='StoreEmployee', related_name="employees") 

    id = models.AutoField(primary_key=True)
    name = models.CharField(max_length=255)
    email = models.EmailField(unique=True)
    phone = models.CharField(max_length=15, unique=True)
    designation = models.CharField(
        max_length=50,
        choices=DESIGNATION_CHOICES,
        default='mobilesell'
    )
    salary = models.DecimalField(max_digits=10, decimal_places=2, null=True, blank=True)
    image = models.ImageField(upload_to='employees/', null=True, blank=True)

    start_date = models.DateField(null=True, blank=True)
    end_date = models.DateField(null=True, blank=True)
    status = models.CharField(max_length=20, choices=STATUS_CHOICES, default='active')

    adhar_number = models.CharField(max_length=12, unique=True)  # Aadhaar has 12 digits
    employee_address = models.TextField(null=True, blank=True)
    dob = models.DateField(null=True, blank=True)
    
    def __str__(self):
        return f"{self.name} ({self.designation})"    



# ==========================
# StoreEmployee Model
# ==========================
class StoreEmployee(models.Model):
    STATUS_CHOICES = [
        ('started', 'Started'),
        ('ended', 'Ended'),
    ]

    emp = models.ForeignKey(Employee, on_delete=models.CASCADE, related_name="store_assignments")
    store = models.ForeignKey(Store, on_delete=models.CASCADE, related_name="employee_assignments")
    status = models.CharField(max_length=10, choices=STATUS_CHOICES, default='started')
    start_date = models.DateField(null=True, blank=True)
    end_date = models.DateField(null=True, blank=True)
    is_manager = models.BooleanField(default=False)  # ✅ Added field

    def __str__(self):
        return f"{self.emp.name} @ {self.store.name} ({'Manager' if self.is_manager else 'Staff'})"



# ==========================
# Category Model
# ==========================
class Category(models.Model):
    id = models.AutoField(primary_key=True)
    name = models.CharField(max_length=255)

    parent = models.ForeignKey(
        'self',
        on_delete=models.CASCADE,
        null=True,
        blank=True,
        related_name="subcategories"
    )

    is_parent = models.BooleanField(default=False)  # ✅ New field

    created_date = models.DateTimeField(auto_now_add=True)
    updated_date = models.DateTimeField(auto_now=True)

    created_by = models.ForeignKey(
        User,
        on_delete=models.SET_NULL,
        null=True,
        blank=True,
        related_name="categories_created"
    )
    updated_by = models.ForeignKey(
        User,
        on_delete=models.SET_NULL,
        null=True,
        blank=True,
        related_name="categories_updated"
    )

    def __str__(self):
        return self.name

    
class Product(models.Model):
    id = models.AutoField(primary_key=True)
    product_code = models.CharField(max_length=100, unique=True)
    category = models.ForeignKey(Category, on_delete=models.SET_NULL, null=True, related_name="products")
    product_name = models.CharField(max_length=255)

    cost_price = models.DecimalField(max_digits=10, decimal_places=2)
    mrp = models.DecimalField(max_digits=10, decimal_places=2)
    selling_price = models.DecimalField(max_digits=10, decimal_places=2)
    min_selling_price = models.DecimalField(max_digits=10, decimal_places=2, null=True, blank=True)

    bar_code = models.CharField(max_length=255, null=True, blank=True)

    created = models.DateTimeField(auto_now_add=True)
    updated = models.DateTimeField(auto_now=True)

    created_by = models.ForeignKey(User, on_delete=models.SET_NULL, null=True, blank=True, related_name="products_created")
    updated_by = models.ForeignKey(User, on_delete=models.SET_NULL, null=True, blank=True, related_name="products_updated")

    quantity = models.PositiveIntegerField(default=0)
    vendor = models.CharField(max_length=255, null=True, blank=True)
    store = models.ForeignKey(Store, on_delete=models.CASCADE, related_name="products")

    in_stock = models.BooleanField(default=True)

    def __str__(self):
        return f"{self.product_name} ({self.product_code})"    
    
class Sell(models.Model):
    SELL_TYPE_CHOICES = [
        ('repairing', 'Repairing'),
        ('mobile', 'Mobile'),
        ('accessories', 'Accessories'),
    ]

    PAYMENT_METHOD_CHOICES = [
        ('cash', 'Cash'),
        ('paytm', 'Paytm'),
        ('card', 'Card'),
        ('upi', 'UPI'),
    ]

    id = models.AutoField(primary_key=True)
    product = models.ForeignKey(Product, on_delete=models.CASCADE, related_name="sales")
    quantity = models.PositiveIntegerField()
    sell_date = models.DateTimeField(auto_now_add=True)
    amount = models.DecimalField(max_digits=10, decimal_places=2)

    sell_type = models.CharField(max_length=20, choices=SELL_TYPE_CHOICES)
    payment_method = models.CharField(max_length=20, choices=PAYMENT_METHOD_CHOICES, default='cash')

    selling_by = models.ForeignKey(User, on_delete=models.SET_NULL, null=True, blank=True, related_name="sales_done")

    def __str__(self):
        return f"Sale of {self.product.product_name} ({self.quantity}) on {self.sell_date.date()}"    
    
class Payment(models.Model):
    PAYMENT_MODE_CHOICES = [
        ('cash', 'Cash'),
        ('paytm', 'Paytm'),
        ('card', 'Card'),
        ('upi', 'UPI'),
    ]

    id = models.AutoField(primary_key=True)
    product = models.ForeignKey(Product, on_delete=models.CASCADE, related_name="payments")
    sell = models.ForeignKey(Sell, on_delete=models.CASCADE, related_name="payments")
    payment_date = models.DateTimeField(auto_now_add=True)
    payment_mode = models.CharField(max_length=20, choices=PAYMENT_MODE_CHOICES, default='cash')

    def __str__(self):
        return f"Payment for {self.sell.product.product_name} ({self.payment_mode})"    
    
# class Payment1(models.Model):
#     store = models.ForeignKey(Store, on_delete=models.CASCADE, related_name="payments")
#     product_name = models.CharField(max_length=255)
#     sell_type = models.CharField(max_length=20)
#     payment_amount = models.DecimalField(max_digits=10, decimal_places=2)
#     loan_number = models.CharField(max_length=100, blank=True, null=True)
#     emi_tenure = models.IntegerField(blank=True, null=True)
#     emi_per_month = models.DecimalField(max_digits=10, decimal_places=2, blank=True, null=True)
#     payment_date = models.DateTimeField(auto_now_add=True)    

#     def __str__(self):
#         return f"{self.product_name} - {self.sell_type} - {self.payment_amount}"
    

class Payment1(models.Model):
    store = models.ForeignKey(
        Store,
        on_delete=models.CASCADE,
        related_name="payments",
        null=True,      # allow NULL in old rows
        blank=True      # allow blank in admin/forms
    )
    product_name = models.CharField(max_length=255)
    sell_type = models.CharField(max_length=20)
    payment_amount = models.DecimalField(max_digits=10, decimal_places=2)
    loan_number = models.CharField(max_length=100, blank=True, null=True)
    emi_tenure = models.IntegerField(blank=True, null=True)
    emi_per_month = models.DecimalField(max_digits=10, decimal_places=2, blank=True, null=True)
    payment_date = models.DateTimeField(auto_now_add=True)

    def __str__(self):
        return f"{self.product_name} - {self.sell_type} - {self.payment_amount}"



class EMI(models.Model):
    payment = models.ForeignKey(Payment1, on_delete=models.CASCADE, related_name="emis")
    emi_number = models.IntegerField()  # e.g., 1st EMI, 2nd EMI, etc.
    emi_amount = models.DecimalField(max_digits=10, decimal_places=2)
    due_date = models.DateField()
    paid = models.BooleanField(default=False)
    created_at = models.DateTimeField(default=timezone.now)
   

    def __str__(self):
        return f"EMI {self.emi_number} for Loan {self.payment.loan_number}"    




# class Sell1(models.Model):
#     product = models.ForeignKey(Product, on_delete=models.CASCADE)
#     quantity = models.PositiveIntegerField(default=1)
#     amount = models.DecimalField(max_digits=10, decimal_places=2)
#     sell_type = models.IntegerField(choices=((0, 'Full Payment'), (1, 'EMI')))
#     payment_method = models.IntegerField(choices=((0, 'Cash'), (1, 'Card')))
#     selling_by = models.ForeignKey(User, on_delete=models.CASCADE)
#     sell_date = models.DateTimeField(auto_now_add=True)

#     loan_number = models.CharField(max_length=100, blank=True, null=True)
#     emi_tenure = models.PositiveIntegerField(blank=True, null=True)
#     emi_per_month = models.DecimalField(max_digits=10, decimal_places=2, blank=True, null=True)    