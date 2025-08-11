from django.contrib import admin
from .models import Teacher, Subject, Classroom, TimetableSlot, Message

admin.site.register(Subject)
admin.site.register(Classroom)
admin.site.register(TimetableSlot)

@admin.register(Teacher)
class TeacherAdmin(admin.ModelAdmin):
    list_display = ('user','phone')

@admin.register(Message)
class MessageAdmin(admin.ModelAdmin):
    list_display = ('teacher','reason','created_at','handled')
