from typing import List, Dict

class CartService:
    @staticmethod
    def calculate_total(items: List[Dict]) -> float:
        """Считает общую сумму корзины."""
        return sum(item['price'] * item['quantity'] for item in items)

    @staticmethod
    def add_item(cart: List[Dict], product_id: int, price: float, quantity: int = 1) -> List[Dict]:
        """Добавляет товар или увеличивает количество, если он уже есть."""
        for item in cart:
            if item['product_id'] == product_id:
                item['quantity'] += quantity
                return cart
        cart.append({"product_id": product_id, "price": price, "quantity": quantity})
        return cart