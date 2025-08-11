from django.shortcuts import render, redirect
from django.contrib.auth import login, logout, authenticate
from django.contrib.auth.decorators import login_required
from django.http import HttpResponse
from django.template.loader import render_to_string
from xhtml2pdf import pisa
from .forms import LoginForm, MessageForm
from .models import Teacher, TimetableSlot, Message
from .generators import run_genetic_algorithm

def login_view(request):
    if request.method == 'POST':
        form = LoginForm(request, data=request.POST)
        if form.is_valid():
            user = form.get_user()
            login(request, user)
            if user.is_staff:
                return redirect('timetable:admin_dashboard.html')
            return redirect('timetable:teacher_dashboard.html')
    else:
        form = LoginForm()
    return render(request, 'timetable/login.html', {'form': form})

def logout_view(request):
    logout(request)
    return redirect('timetable:login')


def admin_dashboard(request):
    if not request.user.is_staff:
        return redirect('timetable:teacher_dashboard.html')
    teachers = Teacher.objects.all()
    messages = Message.objects.filter(handled=False).order_by('-created_at')
    if request.method == 'POST' and request.POST.get('action') == 'generate':
        weeks = int(request.POST.get('weeks', 1))
        run_genetic_algorithm(weeks=weeks)
        return redirect('timetable:admin_dashboard.html')
    return render(request, 'timetable/admin_dashboard.html', {'teachers': teachers, 'messages': messages})

@login_required
def teacher_dashboard(request):
    teacher = Teacher.objects.get(user=request.user)
    slots = TimetableSlot.objects.filter(teacher=teacher).order_by('day','period')
    form = MessageForm()
    return render(request, 'timetable/teacher_dashboard.html', {'slots': slots, 'form': form})

@login_required
def send_message(request):
    if request.method == 'POST':
        form = MessageForm(request.POST)
        if form.is_valid():
            msg = form.save(commit=False)
            msg.teacher = Teacher.objects.get(user=request.user)
            msg.save()
            return redirect('timetable:teacher_dashboard.html')
    return redirect('timetable:teacher_dashboard.html')

@login_required
def generate_timetable(request):
    run_genetic_algorithm(weeks=1)
    return HttpResponse('Generated')

@login_required
def download_pdf(request):
    slots = TimetableSlot.objects.all().order_by('week','day','period')
    html = render_to_string('timetable/timetable_pdf.html', {'slots': slots})
    response = HttpResponse(content_type='application/pdf')
    response['Content-Disposition'] = 'attachment; filename="timetable.pdf"'
    pisa_status = pisa.CreatePDF(html, dest=response)
    if pisa_status.err:
        return HttpResponse('We had errors <pre>' + html + '</pre>')
    return response
