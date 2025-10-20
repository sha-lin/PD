# dashboard/forms_preproduction.py
from django import forms
from .models import DesignArtwork, SampleRequest, ProofApproval

class ArtworkForm(forms.ModelForm):
    class Meta:
        model = DesignArtwork
        fields = ['file', 'version', 'status', 'remarks']
        widgets = {
            'version': forms.NumberInput(attrs={'class':'form-control','min':1}),
            'status': forms.Select(attrs={'class':'form-select'}),
            'remarks': forms.Textarea(attrs={'class':'form-control','rows':2}),
        }

class SampleRequestForm(forms.ModelForm):
    class Meta:
        model = SampleRequest
        fields = ['sample_required', 'sample_cost', 'remarks']
        widgets = {
            'sample_required': forms.CheckboxInput(),
            'sample_cost': forms.NumberInput(attrs={'class':'form-control'}),
            'remarks': forms.Textarea(attrs={'class':'form-control','rows':2}),
        }

class ProofApprovalForm(forms.ModelForm):
    class Meta:
        model = ProofApproval
        fields = ['proof_file', 'notes']
        widgets = {
            'notes': forms.Textarea(attrs={'class':'form-control','rows':2}),
        }
