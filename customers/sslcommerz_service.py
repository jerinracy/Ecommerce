from django.views import View
from django.shortcuts import redirect, get_object_or_404
from orders.models import Order
from products.models import Cart
from django.views.decorators.csrf import csrf_exempt
from django.utils.decorators import method_decorator

@method_decorator(csrf_exempt, name="dispatch")
class SSLCommerzSuccessView(View):
    def post(self, request):
        tran_id = request.POST.get("tran_id")

        order = Order.objects.filter(status=Order.Status.PENDING).last()

        order.status = Order.Status.CONFIRMED
        order.save()

        Cart.objects.filter(customer=order.customer).first().items.all().delete()

        return redirect("customers:order_success", order_id=order.id)


@method_decorator(csrf_exempt, name="dispatch")
class SSLCommerzFailView(View):
    def post(self, request):
        return redirect("customers:checkout")


@method_decorator(csrf_exempt, name="dispatch")
class SSLCommerzCancelView(View):
    def post(self, request):
        return redirect("customers:checkout")

