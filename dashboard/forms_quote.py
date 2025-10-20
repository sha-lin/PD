# dashboard/forms_quote.py
from django import forms
from .models import Quote, CommunicationLog

class QuoteCreateForm(forms.ModelForm):
    class Meta:
        model = Quote
        fields = ['base_cost', 'estimated_vendor_price', 'selling_price', 'notes']
        widgets = {
            'base_cost': forms.NumberInput(attrs={'class': 'form-control'}),
            'estimated_vendor_price': forms.NumberInput(attrs={'class': 'form-control'}),
            'selling_price': forms.NumberInput(attrs={'class': 'form-control'}),
            'notes': forms.Textarea(attrs={'class': 'form-control', 'rows': 3}),
        }

class QuoteOverrideForm(forms.Form):
    selling_price = forms.DecimalField(max_digits=12, decimal_places=2, widget=forms.NumberInput(attrs={'class':'form-control'}))
    notes = forms.CharField(widget=forms.Textarea(attrs={'class':'form-control','rows':3}), required=True)

class CommunicationForm(forms.ModelForm):
    class Meta:
        model = CommunicationLog
        fields = ['message']
        widgets = {
            'message': forms.Textarea(attrs={'class':'form-control', 'rows': 3}),
        }
