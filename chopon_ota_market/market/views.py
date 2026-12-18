
import re
from decimal import Decimal

from django.shortcuts import render, redirect, get_object_or_404
from django.contrib.auth import login, logout
from django.contrib.auth.forms import UserCreationForm, AuthenticationForm
from django.contrib import messages

from .models import Product, Category, Order, OrderItem


def get_cart_count(request):
    cart = request.session.get('cart', {})
    return sum(cart.values())


def home(request):
    products = Product.objects.filter(available=True)
    categories = Category.objects.all()

    search = request.GET.get('q', '')
    category_id = request.GET.get('category', '')

    if search:
        products = products.filter(name__icontains=search)

    if category_id:
        products = products.filter(category_id=category_id)

    return render(request, 'index.html', {
        'products': products,
        'categories': categories,
        'cart_count': get_cart_count(request),
    })


def cart(request):
    cart_data = request.session.get('cart', {})
    cart_items = []
    total = Decimal('0.00')

    for product_id, quantity in cart_data.items():
        product = get_object_or_404(Product, id=product_id)
        item_total = product.price * quantity

        cart_items.append({
            'product': product,
            'quantity': quantity,
            'total': item_total,
        })

        total += item_total

    return render(request, 'cart.html', {
        'cart_items': cart_items,
        'total': total,
        'cart_count': get_cart_count(request),
    })


def add_to_cart(request, product_id):
    product = get_object_or_404(
        Product,
        id=product_id,
        available=True
    )

    cart_data = request.session.get('cart', {})
    product_id = str(product.id)

    cart_data[product_id] = cart_data.get(product_id, 0) + 1

    request.session['cart'] = cart_data
    request.session.modified = True

    return redirect('cart')


def remove_from_cart(request, product_id):
    cart_data = request.session.get('cart', {})
    product_id = str(product_id)

    if product_id in cart_data:
        del cart_data[product_id]

    request.session['cart'] = cart_data
    request.session.modified = True

    return redirect('cart')


def checkout(request):
    cart_data = request.session.get('cart', {})

    if not cart_data:
        messages.error(request, 'Savatingiz bo‘sh!')
        return redirect('cart')

    if request.method == 'POST':
        customer_name = request.POST.get('customer_name', '').strip()
        phone = request.POST.get('phone', '').strip()
        address = request.POST.get('address', '').strip()

        if not customer_name or not phone or not address:
            messages.error(request, 'Barcha maydonlarni to‘ldiring!')
            return redirect('cart')

        total = Decimal('0.00')
        products = []

        for product_id, quantity in cart_data.items():
            product = get_object_or_404(
                Product,
                id=product_id,
                available=True
            )

            total += product.price * quantity
            products.append((product, quantity))

        order = Order.objects.create(
            user=request.user if request.user.is_authenticated else None,
            customer_name=customer_name,
            phone=phone,
            address=address,
            total_price=total,
        )

        for product, quantity in products:
            OrderItem.objects.create(
                order=order,
                product=product,
                quantity=quantity,
                price=product.price,
            )

        request.session['cart'] = {}
        request.session.modified = True

        messages.success(request, 'Buyurtmangiz qabul qilindi!')
        return redirect('home')

    return redirect('cart')


def register(request):
    form = UserCreationForm(request.POST or None)

    if request.method == 'POST':
        if form.is_valid():
            user = form.save()
            login(request, user)

            messages.success(
                request,
                'Ro‘yxatdan muvaffaqiyatli o‘tdingiz!'
            )

            return redirect('home')

    return render(request, 'register.html', {
        'form': form,
        'cart_count': get_cart_count(request),
    })


def login_view(request):
    form = AuthenticationForm(
        request,
        data=request.POST or None
    )

    if request.method == 'POST':
        username = request.POST.get('username', '').strip()
        password = request.POST.get('password', '')

        if not username or not username[0].isupper():
            form.add_error(
                'username',
                'Login birinchi harfi katta bo‘lishi kerak!'
            )

        if not any(char.isupper() for char in password):
            form.add_error(
                'password',
                'Parolda kamida 1 ta katta harf bo‘lishi kerak!'
            )

        if not any(char.isdigit() for char in password):
            form.add_error(
                'password',
                'Parolda kamida 1 ta raqam bo‘lishi kerak!'
            )

        if not form.errors:
            if form.is_valid():
                login(request, form.get_user())

                messages.success(
                    request,
                    'Xush kelibsiz!'
                )

                return redirect('home')

    return render(request, 'login.html', {
        'form': form,
        'cart_count': get_cart_count(request),
    })


def logout_view(request):
    logout(request)
    messages.success(request, 'Hisobdan chiqdingiz!')
    return redirect('home')
