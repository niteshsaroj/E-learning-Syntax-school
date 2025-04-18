from django.http import JsonResponse
from django.contrib.auth.decorators import login_required
from .models import ShopItem, InventoryItem
from Dashboard.models import Coin
from django.shortcuts import render

@login_required
def syntax_store(request):
    return render(request, 'sstore.html')


@login_required
def purchase_item(request, item_id):
    try:
        item = ShopItem.objects.get(id=item_id)
        coin = Coin.objects.get(user=request.user)

        # Check if already purchased
        if InventoryItem.objects.filter(user=request.user, item=item).exists():
            return JsonResponse({'status': 'error', 'message': '❌ Item already purchased'})

        if coin.reward_coins < item.price:
            return JsonResponse({'status': 'error', 'message': '❌ Not enough coins'})

        # Deduct coins
        coin.reward_coins -= item.price
        coin.save()

        # Add to inventory
        InventoryItem.objects.create(user=request.user, item=item)

        return JsonResponse({'status': 'success', 'message': f'✅ Purchased {item.name} is added to your INVENTORY '})

    except ShopItem.DoesNotExist:
        return JsonResponse({'status': 'error', 'message': '❌ Item not found'})
    except Coin.DoesNotExist:
        return JsonResponse({'status': 'error', 'message': '❌ Coin profile missing'})



def shop_view(request):
    items = ShopItem.objects.all()
    coin = None
    owned_item_ids = []

    if request.user.is_authenticated:
        owned_item_ids = InventoryItem.objects.filter(user=request.user).values_list('item__id', flat=True)



    if request.user.is_authenticated:
        try:
            coin = Coin.objects.get(user=request.user)
        except:
            coin = None
    return render(request, 'shop.html', {'items': items, 'coin': coin, 'owned_item_ids': list(owned_item_ids)})

@login_required
def inventory_view(request):
    inventory = InventoryItem.objects.filter(user=request.user)
    return render(request, 'inventory.html', {'inventory': inventory})