from urllib.parse import quote, unquote
from django.shortcuts import redirect
from django.views.generic import ListView, DetailView
from .models import Event


class EventListView(ListView):
    model = Event
    template_name = 'events/event_list.html'
    context_object_name = 'events'

    def get_queryset(self):
        # ใช้ select_related เพื่อดึงข้อมูล Category ใน Query เดียว (แก้ปัญหา N+1 Query)
        return Event.objects.select_related('category').all()

    def get_context_data(self, **kwargs):
        context = super().get_context_data(**kwargs)
        # อ่าน Cookie คอนเสิร์ตที่เพิ่งดูล่าสุด
        context['last_event_id'] = self.request.COOKIES.get('last_event_id')
        raw_title = self.request.COOKIES.get('last_event_title')
        context['last_event_title'] = unquote(raw_title) if raw_title else None
        return context


class EventDetailView(DetailView):
    model = Event
    template_name = 'events/event_detail.html'
    context_object_name = 'event'

    def render_to_response(self, context, **response_kwargs):
        response = super().render_to_response(context, **response_kwargs)
        event = self.object

        # บันทึก Cookie (ใช้ quote รองรับภาษาไทย และตั้งอายุ 7 วัน)
        response.set_cookie(
            'last_event_id',
            str(event.pk),
            max_age=7 * 24 * 60 * 60,
            httponly=True,
            samesite='Lax',
        )
        response.set_cookie(
            'last_event_title',
            quote(event.title),
            max_age=7 * 24 * 60 * 60,
            httponly=True,
            samesite='Lax',
        )
        return response


def clear_recent_cookie(request):
    response = redirect('event-home')
    response.delete_cookie('last_event_id')
    response.delete_cookie('last_event_title')
    return response
