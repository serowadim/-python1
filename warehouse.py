class BusinessError(Exception):
    def __init__(self, status, code):
        super().__init__(code)
        self.status = status
        self.code = code


class Warehouse:
    def __init__(self, stock):
        self.available = stock.copy()
        self.active = {}
        self.used_ids = set()

    def reserve(self, rid, sku, quantity):
        if rid in self.used_ids:
            raise BusinessError(409, "duplicate_id")
        if sku not in self.available:
            raise BusinessError(404, "unknown_sku")
        if quantity < 1:
            raise BusinessError(422, "invalid_quantity")
        if quantity > self.available[sku]:
            raise BusinessError(409, "insufficient_stock")

        self.available[sku] -= quantity
        self.active[rid] = (sku, quantity)
        self.used_ids.add(rid)

    def cancel(self, rid):
        if rid not in self.active:
            raise BusinessError(404, "not_active")
        sku, quantity = self.active.pop(rid)
        self.available[sku] += quantity

    def state(self):
        return {"available": self.available.copy(), "active_ids": sorted(self.active)}
