from django.contrib import admin
from .models import Tarea


class TareaAdmin(admin.ModelAdmin):
    readonly_fields = ('creada',)


admin.site.register(Tarea, TareaAdmin)
