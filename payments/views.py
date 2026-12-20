from django.shortcuts import render, get_object_or_404
from orders.models import Order
from .models import Payment


def process_payment(request):
    order_id = request.session.get('pending_order_id')

    if not order_id:
        return render(request, 'payments/payment_result.html', {
            'error': 'ไม่พบรายการคำสั่งซื้อที่รอชำระเงินใน Session กรุณาทำการจองตั๋วก่อน'
        })

    order = get_object_or_404(Order.objects.select_related('event'), pk=order_id)
    total_amount = order.event.price * order.quantity

    if request.method == 'POST':
        # บันทึกการชำระเงินและอัปเดตสถานะ Order
        Payment.objects.get_or_create(
            order=order,
            defaults={'amount': total_amount, 'status': 'SUCCESS'},
        )
        order.is_paid = True
        order.save()

        # ลบ pending_order_id ออกจาก Session เพื่อป้องกันการจ่ายซ้ำ
        request.session.pop('pending_order_id', None)

        return render(request, 'payments/payment_result.html', {
            'success': True,
            'order': order,
            'total_amount': total_amount,
        })

    return render(request, 'payments/checkout.html', {
        'order': order,
        'total_amount': total_amount,
    })
