from django.shortcuts import render, redirect, get_object_or_404
from django.contrib.auth import login, authenticate, logout
from django.core.exceptions import ObjectDoesNotExist

from .models import *
from .serializers import *

from rest_framework.views import APIView
from rest_framework.permissions import IsAuthenticated
from rest_framework.response import Response
from rest_framework import status


def login_view(request):
    if request.method == 'GET':
        context = {}
        return render(request, 'login.html', context=context)
    elif request.method == 'POST':
        username = request.POST.get('username')
        password = request.POST.get('password')
        if username and password:
            user = authenticate(username=username, password=password)
            if user:
                login(request, user)
                return redirect('main_url')
            else:
                context = {
                    'error': 'Login and/or password incorrect'
                }
                return render(request, 'login.html', context=context)
        else:
            context = {
                'error': 'Login and/or password invalid'
            }
            return render(request, 'login.html', context=context)


def logout_view(request):
    if request.user.is_authenticated:
        logout(request)
    return redirect('main_url')


def main_view(request):
    foods = Food.objects.all()
    context = {
        'foods': []
    }
    counter = 0
    food_row = []
    try:
        cart = Cart.objects.get(user=request.user)
    except ObjectDoesNotExist:
        cart = None
    for food in foods:
        food_row.append(food)
        counter += 1
        if cart:
            try:
                cart_item = CartItem.objects.get(cart=cart, food=food)
                food.quantity = cart_item.quantity
            except ObjectDoesNotExist:
                food.quantity = 0
        if counter % 5 == 0:
            context['foods'].append(food_row.copy())
            food_row = []
    return render(request, 'main.html', context=context)


class CartApiView(APIView):
    permission_classes = [IsAuthenticated]

    def get(self, request):
        cart = get_object_or_404(Cart, user=request.user)
        data = CartSerializer(instance=cart, many=False).data
        return Response(data=data, status=status.HTTP_200_OK)

    def post(self, request):
        action = request.data.get('action')
        if action == 'add':
            food_id = request.data.get('food_id')
            food = get_object_or_404(Food, pk=food_id)
            try:
                cart = Cart.objects.get(user=request.user)
            except ObjectDoesNotExist:
                cart = Cart(user=request.user)
                cart.save()
            try:
                cart_item = CartItem.objects.get(cart=cart, food=food)
            except ObjectDoesNotExist:
                cart_item = CartItem(cart=cart, food=food)
                cart_item.save()
        elif action == 'plus':
            food_id = request.data.get('food_id')
            food = get_object_or_404(Food, pk=food_id)
            try:
                cart = Cart.objects.get(user=request.user)
            except ObjectDoesNotExist:
                cart = Cart(user=request.user)
                cart.save()
            try:
                cart_item = CartItem.objects.get(cart=cart, food=food)
                cart_item.quantity += 1
                cart_item.save()
            except ObjectDoesNotExist:
                cart_item = CartItem(cart=cart, food=food)
                cart_item.save()
        elif action == 'minus':
            food_id = request.data.get('food_id')
            food = get_object_or_404(Food, pk=food_id)
            try:
                cart = Cart.objects.get(user=request.user)
            except ObjectDoesNotExist:
                cart = Cart(user=request.user)
                cart.save()
            try:
                cart_item = CartItem.objects.get(cart=cart, food=food)
                cart_item.quantity -= 1
                cart_item.save()
            except ObjectDoesNotExist:
                pass
        return Response(data={'message': 'success'}, status=status.HTTP_200_OK)
