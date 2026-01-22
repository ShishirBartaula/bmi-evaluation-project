from django.shortcuts import render, redirect
from rest_framework import viewsets, status
from rest_framework.response import Response
from .models import Observation
from .serializers import FHIRPatientSerializer
from .forms import PatientForm

# Create your views here.
def Home(request):
    # Handle Form Submission (POST)
    if request.method == 'POST':
        form = PatientForm(request.POST)
        if form.is_valid():
            observation = form.save(commit=False)
            
            # Calculate BMI and Risk
            height_meter = observation.height / 100
            observation.bmi = round(observation.weight / (height_meter * height_meter), 1)
            
            # Determine Risk
            if observation.bmi < 18.5:
                observation.risk_category = "Underweight"
            elif 18.5 <= observation.bmi < 25:
                observation.risk_category = "Normal"
            elif 25 <= observation.bmi < 30:
                observation.risk_category = "Overweight"
            else:
                observation.risk_category = "Obese"
                observation.high_risk = True
            
            if observation.systolic_bp >= 140 or observation.diastolic_bp >= 90:
                observation.high_risk = True
            
            observation.save()
            return redirect('home')
    else:
        form = PatientForm()

    # Handle List and Filtering (GET)
    observations = Observation.objects.all().order_by('-created_at')
    
    # Simple Search
    search_query = request.GET.get('search')
    if search_query:
        observations = observations.filter(p_id__icontains=search_query)
        
    # Simple Category Filter
    category_filter = request.GET.get('category')
    if category_filter and category_filter != 'All':
        observations = observations.filter(risk_category=category_filter)

    context = {
        'form': form,
        'observations': observations,
    }
    return render(request, "index.html", context)

class ObservationViewSet(viewsets.ModelViewSet):
    queryset = Observation.objects.all().order_by('-created_at')
    serializer_class = FHIRPatientSerializer

    def list(self, request, *args, **kwargs):
        queryset = self.get_queryset()
        
        # Filter by Patient ID (Search)
        search_query = request.query_params.get('search', None)
        if search_query:
            queryset = queryset.filter(p_id__icontains=search_query)

        # Filter by Risk Category
        category_filter = request.query_params.get('category', None)
        if category_filter and category_filter != 'All':
            queryset = queryset.filter(risk_category__iexact=category_filter)

        serializer = self.get_serializer(queryset, many=True)
        return Response(serializer.data)

    def create(self, request, *args, **kwargs):
        serializer = self.get_serializer(data=request.data)
        serializer.is_valid(raise_exception=True)
        self.perform_create(serializer)
        headers = self.get_success_headers(serializer.data)
        return Response(serializer.data, status=status.HTTP_201_CREATED, headers=headers)
