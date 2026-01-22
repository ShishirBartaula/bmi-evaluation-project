from rest_framework import serializers
from .models import Observation

class FHIRPatientSerializer(serializers.ModelSerializer):
    class Meta:
        model = Observation
        fields = '__all__'

    def to_representation(self, instance):
        """
        Convert the Observation model instance into a FHIR R4 compliant JSON structure.
        """
        return {
            "resourceType": "Observation",
            "id": str(instance.id),
            "status": instance.status,
            "code": {
                "coding": [
                    {
                        "system": "http://loinc.org",
                        "code": "85353-1",
                        "display": "Vital signs, weight, height, head circumference, oxygen saturation and BMI panel"
                    }
                ]
            },
            "subject": {
                "reference": f"Patient/{instance.p_id}"
            },
            "effectiveDateTime": instance.created_at.isoformat(),
            "component": [
                {
                    "code": {
                        "coding": [{"system": "http://loinc.org", "code": "8302-2", "display": "Body height"}]
                    },
                    "valueQuantity": {
                        "value": instance.height,
                        "unit": "cm",
                        "system": "http://unitsofmeasure.org",
                        "code": "cm"
                    }
                },
                {
                    "code": {
                        "coding": [{"system": "http://loinc.org", "code": "29463-7", "display": "Body Weight"}]
                    },
                    "valueQuantity": {
                        "value": instance.weight,
                        "unit": "kg",
                        "system": "http://unitsofmeasure.org",
                        "code": "kg"
                    }
                },
                {
                    "code": {
                        "coding": [{"system": "http://loinc.org", "code": "39156-5", "display": "Body mass index (BMI)"}]
                    },
                    "valueQuantity": {
                        "value": instance.bmi,
                        "unit": "kg/m2",
                        "system": "http://unitsofmeasure.org",
                        "code": "kg/m2"
                    }
                },
                {
                    "code": {
                        "coding": [{"system": "http://loinc.org", "code": "8480-6", "display": "Systolic blood pressure"}]
                    },
                    "valueQuantity": {
                        "value": instance.systolic_bp,
                        "unit": "mmHg",
                        "system": "http://unitsofmeasure.org",
                        "code": "mm[Hg]"
                    }
                },
                {
                    "code": {
                        "coding": [{"system": "http://loinc.org", "code": "8462-4", "display": "Diastolic blood pressure"}]
                    },
                    "valueQuantity": {
                        "value": instance.diastolic_bp,
                        "unit": "mmHg",
                        "system": "http://unitsofmeasure.org",
                        "code": "mm[Hg]"
                    }
                }
            ],
            # Extension to hold our risk category for easier frontend display
            "extension": [
                {
                    "url": "http://example.org/structure/risk-category",
                    "valueString": instance.risk_category
                }
            ]
        }

    def to_internal_value(self, data):
        """
        Parse the FHIR R4 JSON payload back into flat model fields.
        utomatically calculates the risk_category .
        """
        try:
            # Extract Patient ID
            # Expecting "subject": { "reference": "Patient/123" }
            subject_ref = data.get('subject', {}).get('reference', '')
            p_id = subject_ref.split('/')[-1] if '/' in subject_ref else subject_ref

            components = data.get('component', [])
            height = 0.0
            weight = 0.0
            bmi = 0.0
            systolic = 0
            diastolic = 0

            for comp in components:
                code = comp.get('code', {}).get('coding', [{}])[0].get('code')
                value = comp.get('valueQuantity', {}).get('value')
                
                if code == '8302-2':
                    height = value
                elif code == '29463-7':
                    weight = value
                elif code == '39156-5':
                    bmi = value
                elif code == '8480-6':
                    systolic = int(value)
                elif code == '8462-4':
                    diastolic = int(value)
            
            # Determine Risk Category (Backend Validation)
            risk_category = "Normal"
            high_risk = False
            
            if bmi < 18.5:
                risk_category = "Underweight"
            elif 18.5 <= bmi < 25:
                risk_category = "Normal"
            elif 25 <= bmi < 30:
                risk_category = "Overweight"
            else:
                risk_category = "Obese"
                high_risk = True
            
            # Hypertension Check
            if systolic >= 140 or diastolic >= 90:
                high_risk = True

            return {
                'p_id': p_id,
                'height': height,
                'weight': weight,
                'bmi': bmi,
                'systolic_bp': systolic,
                'diastolic_bp': diastolic,
                'risk_category': risk_category,
                'high_risk': high_risk,
                'status': data.get('status', 'final')
            }

        except Exception as e:
            raise serializers.ValidationError(f"Invalid FHIR format: {str(e)}")

