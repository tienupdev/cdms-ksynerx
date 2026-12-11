"""
`Faker`-powered data for emulation of Vietful. Only product SKU/PSKU data uses it
"""

from faker import Faker

fake = Faker()
Faker.seed(5)

PRODUCTS = [
    (fake.unique.bothify("SKU-####"), fake.unique.bothify("PSKU-####"))
    for _ in range(5)
]
WAREHOUSES = ["WH-HCM", "WH-HN"]
CONDITIONS = ["SELLABLE", "DAMAGED"]
