from django import forms
from .models import Observation
from django.contrib.auth.forms import UserCreationForm
from django.contrib.auth.models import User

class PatientForm(forms.ModelForm):
    class Meta:
        model = Observation
        fields = ['p_id', 'height', 'weight', 'systolic_bp', 'diastolic_bp']
        widgets = {
            'p_id': forms.TextInput(attrs={'class': 'form-control', 'placeholder': 'Patient ID'}),
            'height': forms.NumberInput(attrs={'class': 'form-control', 'placeholder': 'cm'}),
            'weight': forms.NumberInput(attrs={'class': 'form-control', 'placeholder': 'kg'}),
            'systolic_bp': forms.NumberInput(attrs={'class': 'form-control', 'placeholder': 'mmHg'}),
            'diastolic_bp': forms.NumberInput(attrs={'class': 'form-control', 'placeholder': 'mmHg'}),
        }