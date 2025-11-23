from django import forms
from .models import Employee,Category  # import your Employee model

# A ModelForm will automatically create form fields for all Employee model fields
class EmployeeForm(forms.ModelForm):
    class Meta:
        model = Employee
        fields = "__all__"   # use all fields of Employee model

class CategoryForm(forms.ModelForm):
    class Meta:
        model = Category
        fields = ['name', 'parent']