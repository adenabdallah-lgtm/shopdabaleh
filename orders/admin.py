from django.contrib import admin
from django.utils.html import format_html
from .models import Order, OrderItem


class OrderItemInline(admin.TabularInline):
    model = OrderItem
    readonly_fields = ['product', 'price', 'quantity', 'get_cost']
    extra = 0

    def get_cost(self, obj):
        return f'{obj.get_cost():.2f} €'
    get_cost.short_description = 'Sous-total'


@admin.register(Order)
class OrderAdmin(admin.ModelAdmin):
    list_display = [
        'id', 'get_full_name', 'email', 'status_badge',
        'payment_badge', 'get_total_cost_display', 'created'
    ]
    list_filter = ['status', 'payment_status', 'created']
    search_fields = ['first_name', 'last_name', 'email']
    date_hierarchy = 'created'
    readonly_fields = ['created', 'updated', 'get_total_cost_display']
    inlines = [OrderItemInline]

    fieldsets = (
        ('Client', {
            'fields': ('first_name', 'last_name', 'email', 'phone')
        }),
        ('Livraison', {
            'fields': ('address', 'postal_code', 'city', 'country', 'note')
        }),
        ('Statuts', {
            'fields': ('status', 'payment_status')
        }),
        ('Informations', {
            'fields': ('created', 'updated', 'get_total_cost_display'),
            'classes': ('collapse',)
        }),
    )

    def get_full_name(self, obj):
        return obj.get_full_name()
    get_full_name.short_description = 'Client'

    def status_badge(self, obj):
        colors = {
            'pending': '#f59e0b',
            'processing': '#3b82f6',
            'shipped': '#8b5cf6',
            'delivered': '#10b981',
            'cancelled': '#ef4444',
        }
        color = colors.get(obj.status, '#6b7280')
        return format_html(
            '<span style="background:{};color:white;padding:2px 8px;'
            'border-radius:9999px;font-size:12px;">{}</span>',
            color, obj.get_status_display()
        )
    status_badge.short_description = 'Statut'

    def payment_badge(self, obj):
        colors = {
            'pending': '#f59e0b',
            'paid': '#10b981',
            'failed': '#ef4444',
            'refunded': '#6b7280',
        }
        color = colors.get(obj.payment_status, '#6b7280')
        return format_html(
            '<span style="background:{};color:white;padding:2px 8px;'
            'border-radius:9999px;font-size:12px;">{}</span>',
            color, obj.get_payment_status_display()
        )
    payment_badge.short_description = 'Paiement'

    def get_total_cost_display(self, obj):
        return f'{obj.get_total_cost():.2f} €'
    get_total_cost_display.short_description = 'Total commande'

# Register your models here.
