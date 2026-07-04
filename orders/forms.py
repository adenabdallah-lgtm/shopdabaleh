from django import forms
from .models import Order


class OrderCreateForm(forms.ModelForm):
    class Meta:
        model = Order
        fields = [
            'first_name', 'last_name', 'email', 'phone',
            'address', 'postal_code', 'city', 'country', 'note'
        ]
        widgets = {
            'first_name': forms.TextInput(attrs={
                'placeholder': 'Jean', 'class': 'form-control'
            }),
            'last_name': forms.TextInput(attrs={
                'placeholder': 'Dupont', 'class': 'form-control'
            }),
            'email': forms.EmailInput(attrs={
                'placeholder': 'jean.dupont@email.com', 'class': 'form-control'
            }),
            'phone': forms.TextInput(attrs={
                'placeholder': '+33 6 12 34 56 78', 'class': 'form-control'
            }),
            'address': forms.TextInput(attrs={
                'placeholder': '12 rue de la Paix', 'class': 'form-control'
            }),
            'postal_code': forms.TextInput(attrs={
                'placeholder': '75001', 'class': 'form-control'
            }),
            'city': forms.TextInput(attrs={
                'placeholder': 'Paris', 'class': 'form-control'
            }),
            'country': forms.TextInput(attrs={
                'class': 'form-control'
            }),
            'note': forms.Textarea(attrs={
                'placeholder': 'Instructions de livraison, commentaires...',
                'class': 'form-control',
                'rows': 3,
            }),
        }
        labels = {
            'first_name': 'Prénom',
            'last_name': 'Nom de famille',
            'email': 'Adresse email',
            'phone': 'Téléphone',
            'address': 'Adresse de livraison',
            'postal_code': 'Code postal',
            'city': 'Ville',
            'country': 'Pays',
            'note': 'Note (optionnel)',
        }


class PaymentSimulationForm(forms.Form):
    """Formulaire de simulation de paiement par carte."""
    card_number = forms.CharField(
        label='Numéro de carte',
        max_length=19,
        widget=forms.TextInput(attrs={
            'placeholder': '4242 4242 4242 4242',
            'class': 'form-control',
            'maxlength': '19',
            'data-mask': 'card',
        })
    )
    card_name = forms.CharField(
        label='Nom sur la carte',
        max_length=100,
        widget=forms.TextInput(attrs={
            'placeholder': 'JEAN DUPONT',
            'class': 'form-control text-uppercase',
        })
    )
    expiry = forms.CharField(
        label='Date d\'expiration',
        max_length=5,
        widget=forms.TextInput(attrs={
            'placeholder': 'MM/AA',
            'class': 'form-control',
            'maxlength': '5',
        })
    )
    cvv = forms.CharField(
        label='CVV',
        max_length=4,
        widget=forms.TextInput(attrs={
            'placeholder': '123',
            'class': 'form-control',
            'maxlength': '4',
        })
    )

    def clean_card_number(self):
        number = self.cleaned_data.get('card_number', '').replace(' ', '')
        if not number.isdigit() or len(number) not in [15, 16]:
            raise forms.ValidationError('Numéro de carte invalide.')
        return number

    def clean_expiry(self):
        expiry = self.cleaned_data.get('expiry', '')
        if len(expiry) != 5 or expiry[2] != '/':
            raise forms.ValidationError('Format invalide. Ex: 12/26')
        month, year = expiry.split('/')
        if not month.isdigit() or not year.isdigit():
            raise forms.ValidationError('Date invalide.')
        if not (1 <= int(month) <= 12):
            raise forms.ValidationError('Mois invalide.')
        return expiry

    def clean_cvv(self):
        cvv = self.cleaned_data.get('cvv', '')
        if not cvv.isdigit() or len(cvv) not in [3, 4]:
            raise forms.ValidationError('CVV invalide.')
        return cvv