from fastapi import FastAPI, HTTPException
from pydantic import BaseModel, Field

app = FastAPI()

products: dict[int, dict] = {
    1: {"id": 1, "code": "SP001", "name": "Keyboard", "price": 500000, "stock": 10},
    2: {"id": 2, "code": "SP002", "name": "Mouse", "price": 300000, "stock": 5},
}

code_to_id: dict[str, int] = {p["code"]: p["id"] for p in products.values()}


class ProductUpdate(BaseModel):
    code: str
    name: str
    price: float
    stock: int

    @staticmethod
    def validate_business_rules(data: "ProductUpdate"):
        if not data.name.strip():
            raise HTTPException(status_code=400, detail="Name must not be empty")
        if data.price <= 0:
            raise HTTPException(status_code=400, detail="Price must be greater than 0")
        if data.stock < 0:
            raise HTTPException(
                status_code=400, detail="Stock must be greater than or equal to 0"
            )


@app.put("/products/{product_id}")
def update_product(product_id: int, payload: ProductUpdate):
    if product_id not in products:
        raise HTTPException(status_code=404, detail="Product not found")

    ProductUpdate.validate_business_rules(payload)

    existing_owner_id = code_to_id.get(payload.code)
    if existing_owner_id is not None and existing_owner_id != product_id:
        raise HTTPException(status_code=400, detail="Product code already exists")

    old_code = products[product_id]["code"]
    if old_code != payload.code:
        del code_to_id[old_code]
        code_to_id[payload.code] = product_id

    products[product_id].update(
        {
            "code": payload.code,
            "name": payload.name,
            "price": payload.price,
            "stock": payload.stock,
        }
    )

    return products[product_id]
