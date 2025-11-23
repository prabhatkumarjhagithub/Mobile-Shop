from django.shortcuts import render, redirect, get_object_or_404
from django.contrib.auth.models import User
from django.views.decorators.csrf import csrf_exempt
from datetime import timedelta
from .models import Employee, StoreEmployee
from .models import Category
from .models import Product
from django import forms
from django.http import JsonResponse
from django.utils import timezone
from django.conf import settings
from .models import Sell, Payment
from .models import Payment1,EMI
from datetime import timedelta, date    
from .forms import EmployeeForm
from .forms import CategoryForm 

# Create your views here.
from .models import Store
def store_list(request):
    stores = Store.objects.all()
    return render(request, "store_list.html", {"stores": stores})


def store_detail(request, store_id):
    
    store = get_object_or_404(Store, id=store_id)
    employees = StoreEmployee.objects.filter(store=store)
    
    all_stores = Store.objects.all()

    return render(request, "store_employee.html", {
        "store": store,
        "employees": employees,
        "all_stores": all_stores,
       
    })

def payment_create(request):
    products = Product.objects.all()

    if request.method == "POST":
        product_id = request.POST.get('product_id')
        product = Product.objects.get(id=product_id)
        sell_type = request.POST.get('sell_type')
        payment_amount = request.POST.get('payment_amount')
        loan_number = request.POST.get('loan_number')
        emi_tenure = request.POST.get('emi_tenure')
        emi_per_month = request.POST.get('emi_per_month')

        Payment.objects.create(
            product=product,
            sell_type=sell_type,
            amount=payment_amount,
            loan_number=loan_number if sell_type == 'EMI' else None,
            emi_tenure=emi_tenure if sell_type == 'EMI' else None,
            emi_per_month=emi_per_month if sell_type == 'EMI' else None,
            payment_date=timezone.now(),
        )

        return redirect('payment_list', store_id=product.store.id)

    # For GET request, return the form page
    return render(request, "payment_create.html", {
        "products": products
    })



def payment_create(request):
    if request.method == "POST":
        # 👉 Case 1: EMI payment update
        action = request.POST.get("action")
        if action == "pay_emi":
            emi_id = request.POST.get("emi_id")
            try:
                emi = EMI.objects.get(id=emi_id)

                # Check if this EMI belongs to the current month (optional)
                today = timezone.now().date()
                if emi.due_date.month != today.month or emi.due_date.year != today.year:
                    return JsonResponse({
                        "success": False,
                        "error": "This EMI is not due this month."
                    })

                emi.paid = True
                emi.save()

                return JsonResponse({
                    "success": True,
                    "emi_id": emi.id,
                    "emi_number": emi.emi_number,
                    "emi_amount": float(emi.emi_amount)
                })
            except EMI.DoesNotExist:
                return JsonResponse({"success": False, "error": "EMI not found."})

        # 👉 Case 2: Normal Payment create
        product_name = request.POST.get("product_name")
        sell_type = request.POST.get("sell_type")
        payment_amount = request.POST.get("payment_amount")
        loan_number = request.POST.get("loan_number")
        emi_tenure = request.POST.get("emi_tenure")
        emi_per_month = request.POST.get("emi_per_month")

        # Save Payment
        payment = Payment1.objects.create(
            product_name=product_name,
            sell_type=sell_type,
            payment_amount=payment_amount,
            loan_number=loan_number if sell_type == "EMI" else None,
            emi_tenure=emi_tenure if sell_type == "EMI" else None,
            emi_per_month=emi_per_month if sell_type == "EMI" else None,
            payment_date=timezone.now()
        )

        # If EMI, create EMI records
        if sell_type == "EMI" and emi_tenure and emi_per_month:
            start_date = timezone.now().date()
            emi_tenure = int(emi_tenure)
            emi_per_month = float(emi_per_month)
            for i in range(1, emi_tenure + 1):
                EMI.objects.create(
                    payment=payment,
                    emi_number=i,
                    emi_amount=emi_per_month,
                    due_date=start_date + timedelta(days=30*(i+1)),
                    paid=False
                )

        # ✅ Return something
        if request.headers.get("x-requested-with") == "XMLHttpRequest":
            return JsonResponse({"success": True, "payment_id": payment.id})
        else:
            return redirect("sell_list", store_id=1)  # adjust with your store_id logic

    # If not POST
    return render(request, "payment_form.html")  # fallback



def sell_list(request, store_id):
   
    store = get_object_or_404(Store, id=store_id)
    all_stores = Store.objects.all()
    payments = Payment1.objects.filter(store=store).order_by('-payment_date')  
    
    return render(request, 'sell_list.html', {
        'store': store,
        'all_stores': all_stores,
        'payments': payments,
    })




def emi_detail(request, store_id, payment_id):
    # ✅ Get store from URL
    store = get_object_or_404(Store, id=store_id)
    
    # ✅ Get the specific payment linked to this store
    # payment = get_object_or_404(Payment1, id=payment_id)
   
    payment = get_object_or_404(Payment1, id=payment_id, store_id=store.id)
    
    
    # ✅ Get all EMIs linked to this payment
    emis = EMI.objects.filter(payment=payment).order_by("emi_number")

    return render(request, "emi_detail.html", {
        "payment": payment,
        "emis": emis,
        "store": store,
        "all_stores": Store.objects.all(),
    })



def pay_emi(request, emi_id):
    emi = get_object_or_404(EMI, id=emi_id)
    emi.paid = True
    emi.save()
    payment = emi.payment
    store = payment.store
    return redirect('emi_detail', store_id=store.id, payment_id=payment.id)

# helper: generate EMIs automatically when new EMI payment is added
def create_emis(payment):
    """Generate EMI rows if not already created."""
    if payment.sell_type == "EMI" and not EMI.objects.filter(payment=payment).exists():
        start_date = date.today()
        for i in range(1, payment.emi_tenure + 1):
            EMI.objects.create(
                payment=payment,
                emi_number=i,
                due_date=start_date + timedelta(days=30 * i),
                amount=payment.emi_per_month,
                paid=False,
            )



def create_emis(payment, emi_tenure, emi_per_month):
    start_date = timezone.now().date()
    for i in range(emi_tenure):
        EMI.objects.create(
            payment=payment,
            emi_number=i + 1,
            emi_amount=emi_per_month,
            due_date=start_date + timedelta(days=30*(i+1)),  # monthly gap
        )
   
   

    
# List employees
def employee_list(request):
    employees = Employee.objects.all()
    return render(request, "store_employee.html", {"employees": employees})

# Create employee
def employee_create(request):
    if request.method == "POST":
        form = EmployeeForm(request.POST, request.FILES)
        if form.is_valid():
            form.save()
            return redirect("employee_list")
    else:
        form = EmployeeForm()
    return render(request, "employee_form.html", {"form": form})




def category_list_view(request,store_id):
    store = Store.objects.get(id=store_id)   
    all_stores = Store.objects.all()
    categories = Category.objects.filter(parent__isnull=True)  # only top-level categories
    return render(request, "category_list.html", {"categories": categories, "store":store, "all_stores": all_stores})



def add_category(request):
    if request.method == "POST":
        form = CategoryForm(request.POST)
        if form.is_valid():
            form.save()
            return redirect("category_list")  # after saving, go back to list
    else:
        form = CategoryForm()

    return render(request, "category_form.html", {"form": form})



def product_list(request, store_id):
    store = get_object_or_404(Store, id=store_id)
    products = Product.objects.filter(store=store)
    all_stores = Store.objects.all()
    return render(request, "product_list.html", {
        "products": products,
        "store": store,
        "selling_type": {'0': 'EMI', '1': 'Full_payment'},
        "all_stores": all_stores,
    })





# Sell detail
def sell_detail(request, sell_id):
    sell = get_object_or_404(Sell, id=sell_id)
    return render(request, "sell_detail.html", {"sell": sell})

# Payment list
def payment_list(request,store_id):
    payments = Payment.objects.all().order_by('-payment_date')
    store=Store.objects.get(id=store_id)
    all_stores = Store.objects.all()
    return render(request, "payment_list.html", {"payments": payments, "store":store, "all_stores": all_stores,})

# Payment detail
def payment_detail(request, payment_id): 
    payment = get_object_or_404(Payment, id=payment_id)
    return render(request, "payment_detail.html", {"payment": payment})


def update_emi_status(request, emi_id):
    emi = get_object_or_404(EMI, id=emi_id)
    if request.method == "POST":
        status = request.POST.get("status")
        emi.paid = True if status == "paid" else False
        emi.save()
        return JsonResponse({"success": True, "status": status})
    return JsonResponse({"success": False})




def update_emi_status(request):
    if request.method == "POST":
        emi_id = request.POST.get("emi_id")
        new_status = request.POST.get("new_status")

        try:
            emi = EMI.objects.get(id=emi_id)
            emi.paid = (new_status == "True")
            emi.save()
            return JsonResponse({"success": True})
        except EMI.DoesNotExist:
            return JsonResponse({"success": False, "error": "EMI not found"})

    return JsonResponse({"success": False, "error": "Invalid request"})