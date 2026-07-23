from django import forms
from .models import Client, Salesperson, Project, ProjectCost


class ClientForm(forms.ModelForm):
    class Meta:
        model = Client
        fields = ['name', 'location', 'contact_number', 'salesperson']
        widgets = {
            'name': forms.TextInput(attrs={'placeholder': 'e.g. Ali Traders'}),
            'location': forms.TextInput(attrs={'placeholder': 'e.g. Karachi'}),
            'contact_number': forms.TextInput(attrs={'placeholder': 'e.g. 923001234567'}),
        }
class SalespersonForm(forms.ModelForm):
    class Meta:
        model = Salesperson
        fields = ['name', 'contact_number', 'email', 'status']
        widgets = {
            'name': forms.TextInput(attrs={'placeholder': 'e.g. Hassan Raza'}),
            'contact_number': forms.TextInput(attrs={'placeholder': 'e.g. 923001112223'}),
            'email': forms.EmailInput(attrs={'placeholder': 'e.g. hassan@mercury.com'}),
        }
class ProjectForm(forms.ModelForm):
    class Meta:
        model = Project
        fields = ['client', 'status', 'payment_status', 'project_type', 'total_project_cost']
        widgets = {
            'total_project_cost': forms.NumberInput(attrs={'class': 'tpc', 'placeholder': '0'}),
        }


class ProjectCostForm(forms.ModelForm):
    class Meta:
        model = ProjectCost
        fields = ['panels', 'structure', 'electrical', 'labor', 'transportation',
                  'net_metering', 'battery', 'inverter']
        widgets = {
            'panels': forms.NumberInput(attrs={'class': 'cost', 'placeholder': '0'}),
            'structure': forms.NumberInput(attrs={'class': 'cost', 'placeholder': '0'}),
            'electrical': forms.NumberInput(attrs={'class': 'cost', 'placeholder': '0'}),
            'labor': forms.NumberInput(attrs={'class': 'cost', 'placeholder': '0'}),
            'transportation': forms.NumberInput(attrs={'class': 'cost', 'placeholder': '0'}),
            'net_metering': forms.NumberInput(attrs={'class': 'cost', 'placeholder': '0'}),
            'battery': forms.NumberInput(attrs={'class': 'cost', 'placeholder': '0'}),
            'inverter': forms.NumberInput(attrs={'class': 'cost', 'placeholder': '0'}),
        }