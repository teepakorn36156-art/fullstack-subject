from django.shortcuts import render, get_object_or_404, redirect
from events.models import Event
from .models import Order
from .forms import OrderForm


def create_order(request, event_id):
    event = get_object_or_404(Event, pk=event_id)

    if request.method == 'POST':
        form = OrderForm(request.POST, event=event)
        if form.is_valid():
            # 1. สร้าง object Order แต่ยังไม่บันทึกลง DB ทันที
            order = form.save(commit=False)
            order.event = event
            order.save()

            # 2. ตัดจำนวนตั๋วคงเหลือของ Event
            event.available_tickets -= order.quantity
            event.save()

            # 3. เก็บข้อมูลคำสั่งซื้อลง Session
            request.session['pending_order_id'] = order.id
            request.session.setdefault('recent_orders', [])
            request.session['recent_orders'].append(order.id)
            request.session.modified = True

            # ใช้ PRG Pattern (Post/Redirect/Get) ป้องกันการกด Refresh แล้วสั่งซื้อซ้ำ
            return redirect('order-success', order_id=order.id)
    else:
        form = OrderForm(event=event)

    return render(request, 'orders/order_form.html', {
        'form': form,
        'event': event,
    })


def order_success(request, order_id):
    order = get_object_or_404(Order.objects.select_related('event'), pk=order_id)
    total_price = order.event.price * order.quantity
    return render(request, 'orders/order_success.html', {
        'order': order,
        'total_price': total_price,
    })


def my_session_orders(request):
    order_ids = request.session.get('recent_orders', [])
    orders = Order.objects.select_related('event').filter(id__in=order_ids).order_by('-created_at')
    return render(request, 'orders/my_orders.html', {
        'orders': orders,
        'session_key': request.session.session_key,
    })
