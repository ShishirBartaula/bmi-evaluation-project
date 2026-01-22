from django.db import models
from django.contrib.auth.models import User

# Create your models here.

class Observation(models.Model):
    p_id = models.CharField(max_length=50)
    status = models.CharField(max_length=20, default="final")
    weight = models.FloatField(default=False) # kg
    height = models.FloatField(default=False) # cm
    bmi = models.FloatField()
    systolic_bp = models.IntegerField()  #upper blood pressure
    diastolic_bp = models.IntegerField()  #lower blood pressure
    risk_category = models.CharField(max_length=20)  # Underweight, Normal, Overweight, Obese
    high_risk = models.BooleanField(default=False)
    created_at = models.DateTimeField(auto_now_add=True)


    def __str__(self):
        return f'{self.p_id}-{self.bmi}'